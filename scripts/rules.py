#!/usr/bin/env python3
"""Check and render the rule notes: every methodology rule links its reason and implementation.

rules.json is the one source. Each rule has an id, the page and heading it belongs to,
one line of text, a reason (the issue that explains why the rule exists), a list of
implementations (pull requests or code permalinks), and ai_enforced (true when an AI
that reads the docs enforces the rule, and no code does all of it).

Under the heading of each rule, the page holds a generated note between two markers:

    <!-- rule:ID -->
    <div class="rule-note" id="rule-ID">...</div>
    <!-- /rule -->

and rules.md holds a generated table of all rules.

Usage:
  scripts/rules.py check     fail (exit 1) on a missing reason, a rule with neither an
                             implementation nor ai_enforced, or a note that is missing,
                             stale, or unknown. No network.
  scripts/rules.py render    write the notes and the rules.md table from rules.json.
  scripts/rules.py states    update the open/closed state of each reason issue with gh
                             (network), then render.
"""
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
OPEN_RE = re.compile(r"^<!-- rule:(\S+) -->$")
CLOSE = "<!-- /rule -->"
INDEX = "rules.md"
INDEX_START = "<!-- rules:start -->"
INDEX_END = "<!-- rules:end -->"

def load(root=ROOT):
    with open(os.path.join(root, "rules.json"), encoding="utf-8") as f:
        return json.load(f)


def ref_label(repo, number, home):
    return f"#{number}" if repo == home else f"{repo.split('/')[1]}#{number}"


def issue_url(repo, number):
    return f"https://github.com/{repo}/issues/{number}"


def impl_link(impl):
    """(url, label, icon name) for one implementation entry."""
    if impl.get("kind") == "pr":
        return (f"https://github.com/{impl['repo']}/pull/{impl['number']}",
                impl["repo"].split("/")[1] + f"#{impl['number']}", "git-merge")
    url = f"https://github.com/{impl['repo']}/blob/{impl['sha']}/{impl['path']}#L{impl['line']}"
    return url, f"{os.path.basename(impl['path'])}:{impl['line']}", "code"


def note(rule, home):
    """The generated note under the heading of a rule: one line of HTML. The GitHub octicons
    (issue-opened, issue-closed, git-merge, code) come from assets/css/site.css."""
    rid = rule["id"]
    r = rule["reason"]
    state = "issue-closed" if r.get("state") == "closed" else "issue-opened"
    parts = [f'<a class="rule-id" href="#rule-{rid}">{rid}</a>',
             f'<a class="rule-reason octicon-{state}" href="{issue_url(r["repo"], r["number"])}" '
             f'title="Reason">Reason {ref_label(r["repo"], r["number"], home)}</a>']
    for impl in rule.get("implementation", []):
        url, label, name = impl_link(impl)
        parts.append(f'<a class="rule-impl octicon-{name}" href="{url}" '
                     f'title="Implementation">{html.escape(label)}</a>')
    if rule.get("ai_enforced"):
        parts.append('<span class="rule-ai" title="No code enforces all of this rule. '
                     'An AI that reads the docs enforces it.">AI-enforced</span>')
    return f'<div class="rule-note" id="rule-{rid}">{" ".join(parts)}</div>'


def block(rule, home):
    return [f"<!-- rule:{rule['id']} -->", note(rule, home), CLOSE]


def md_cell(text):
    return text.replace("|", "\\|")


def index_lines(data):
    home = data["repo"]
    out = ["| Id | Rule | Reason | Implementation | AI-enforced |", "|---|---|---|---|---|"]
    for rule in data["rules"]:
        r = rule["reason"]
        page = rule["file"]
        impls = ", ".join(f"[{label}]({url})" for url, label, _ in map(impl_link, rule.get("implementation", [])))
        out.append("| " + " | ".join([
            f"[{rule['id']}]({page}#rule-{rule['id']})",
            md_cell(rule["text"]),
            f"[{ref_label(r['repo'], r['number'], home)}]({issue_url(r['repo'], r['number'])})",
            impls or "-",
            "yes" if rule.get("ai_enforced") else "no",
        ]) + " |")
    return out


def validate(data):
    """Problems in rules.json itself, as strings."""
    errs = []
    if not REPO_RE.match(str(data.get("repo", ""))):
        errs.append("rules.json: 'repo' must be OWNER/NAME")
    seen = set()
    for i, rule in enumerate(data.get("rules", [])):
        rid = rule.get("id")
        where = f"rule {rid or '#' + str(i)}"
        if not isinstance(rid, str) or not ID_RE.match(rid):
            errs.append(f"{where}: id must be lowercase words joined by '-'")
        elif rid in seen:
            errs.append(f"{where}: id is used twice")
        seen.add(rid)
        for key in ("file", "heading", "text"):
            v = rule.get(key)
            if not isinstance(v, str) or not v.strip() or "\n" in v:
                errs.append(f"{where}: '{key}' must be one non-empty line")
        r = rule.get("reason")
        if not isinstance(r, dict) or not REPO_RE.match(str(r.get("repo", ""))) \
                or not isinstance(r.get("number"), int) or r.get("state") not in ("open", "closed"):
            errs.append(f"{where}: missing reason (an issue: repo, number, state open|closed)")
        impls = rule.get("implementation", [])
        if not isinstance(impls, list):
            errs.append(f"{where}: 'implementation' must be a list")
            impls = []
        for impl in impls:
            if not isinstance(impl, dict) or not REPO_RE.match(str(impl.get("repo", ""))):
                errs.append(f"{where}: an implementation needs a repo")
            elif impl.get("kind") == "pr":
                if not isinstance(impl.get("number"), int):
                    errs.append(f"{where}: a pr implementation needs a number")
            elif impl.get("kind") == "code":
                if not SHA_RE.match(str(impl.get("sha", ""))) or not impl.get("path") \
                        or not isinstance(impl.get("line"), int) or impl["line"] < 1:
                    errs.append(f"{where}: a code implementation needs a full sha, a path and a line")
            else:
                errs.append(f"{where}: implementation kind must be 'pr' or 'code'")
        if not isinstance(rule.get("ai_enforced"), bool):
            errs.append(f"{where}: 'ai_enforced' must be true or false")
        elif not impls and not rule["ai_enforced"]:
            errs.append(f"{where}: has neither an implementation nor the AI-enforced mark")
    return errs


def scan(lines):
    """{id: (start, end)} of the note blocks in a page, and the problems found."""
    found, errs = {}, []
    i = 0
    while i < len(lines):
        m = OPEN_RE.match(lines[i])
        if m:
            end = i + 1
            while end < len(lines) and lines[end] != CLOSE and not OPEN_RE.match(lines[end]):
                end += 1
            if end == len(lines) or lines[end] != CLOSE:
                errs.append(f"line {i + 1}: rule note {m.group(1)} has no end marker")
                i += 1
                continue
            if m.group(1) in found:
                errs.append(f"line {i + 1}: rule note {m.group(1)} is there twice")
            found[m.group(1)] = (i, end)
            i = end
        i += 1
    return found, errs


def heading_before(lines, i):
    j = i - 1
    while j >= 0 and not lines[j].strip():
        j -= 1
    return lines[j] if j >= 0 else ""


def is_heading(line, heading):
    return re.match(r"^#{1,6} ", line) is not None and line.split(" ", 1)[1].strip() == heading


def pages(root):
    out = sorted(f for f in os.listdir(root) if f.endswith(".md"))
    for sub, _, files in os.walk(os.path.join(root, "docs")):
        out += sorted(os.path.relpath(os.path.join(sub, f), root) for f in files if f.endswith(".md"))
    return out


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read().split("\n")


def check(root=ROOT):
    """All problems, as strings. An empty list means the check passes."""
    try:
        data = load(root)
    except (OSError, ValueError) as e:
        return [f"rules.json: {e}"]
    errs = validate(data)
    if errs:
        return errs
    home = data["repo"]
    by_id = {r["id"]: r for r in data["rules"]}
    placed = set()
    for rel in pages(root):
        lines = read(root, rel)
        found, perrs = scan(lines)
        errs += [f"{rel}: {e}" for e in perrs]
        for rid, (start, end) in found.items():
            rule = by_id.get(rid)
            if rule is None:
                errs.append(f"{rel}:{start + 1}: rule note {rid} is not in rules.json")
                continue
            if rule["file"] != rel:
                errs.append(f"{rel}:{start + 1}: rule note {rid} belongs in {rule['file']}")
                continue
            placed.add(rid)
            if not is_heading(heading_before(lines, start), rule["heading"]):
                errs.append(f"{rel}:{start + 1}: rule note {rid} is not right under "
                            f"its heading '{rule['heading']}'")
            if lines[start:end + 1] != block(rule, home):
                errs.append(f"{rel}:{start + 1}: rule note {rid} is stale; run scripts/rules.py render")
    for rid, rule in by_id.items():
        if rid not in placed and rule["file"] in pages(root):
            errs.append(f"{rule['file']}: rule {rid} has no note under '{rule['heading']}'; "
                        "run scripts/rules.py render")
        elif rule["file"] not in pages(root):
            errs.append(f"rule {rid}: page {rule['file']} does not exist")
    try:
        idx = read(root, INDEX)
        s, e = idx.index(INDEX_START), idx.index(INDEX_END)
        if idx[s + 1:e] != index_lines(data):
            errs.append(f"{INDEX}: the rule table is stale; run scripts/rules.py render")
    except (OSError, ValueError):
        errs.append(f"{INDEX}: needs the {INDEX_START} and {INDEX_END} markers")
    return errs


def render(root=ROOT):
    """Write every note and the index table from rules.json. Returns the problems it could not fix."""
    data = load(root)
    errs = validate(data)
    if errs:
        return errs
    home = data["repo"]
    for rel in pages(root):
        lines = read(root, rel)
        found, perrs = scan(lines)
        if perrs:
            errs += [f"{rel}: {e}" for e in perrs]
            continue
        # Drop every old note in this page, then put each rule's note under its heading.
        for start, end in sorted(found.values(), reverse=True):
            del lines[start:end + 1]
            if start < len(lines) and not lines[start].strip() and start > 0 and not lines[start - 1].strip():
                del lines[start]
        for rule in [r for r in data["rules"] if r["file"] == rel]:
            at = [i for i, line in enumerate(lines) if is_heading(line, rule["heading"])]
            if len(at) != 1:
                errs.append(f"{rel}: heading '{rule['heading']}' of rule {rule['id']} "
                            f"is there {len(at)} times")
                continue
            lines[at[0] + 1:at[0] + 1] = [""] + block(rule, home)
        with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    idx = read(root, INDEX)
    s, e = idx.index(INDEX_START), idx.index(INDEX_END)
    idx[s + 1:e] = index_lines(data)
    with open(os.path.join(root, INDEX), "w", encoding="utf-8") as f:
        f.write("\n".join(idx))
    return errs


def states(root=ROOT):
    """Update the state of each reason issue from GitHub (network), then render."""
    path = os.path.join(root, "rules.json")
    data = load(root)
    cache = {}
    for rule in data["rules"]:
        r = rule["reason"]
        key = (r["repo"], r["number"])
        if key not in cache:
            cache[key] = subprocess.run(
                ["gh", "issue", "view", str(r["number"]), "-R", r["repo"], "--json", "state", "-q", ".state"],
                check=True, capture_output=True, text=True).stdout.strip().lower()
        r["state"] = cache[key]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    return render(root)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    fn = {"check": check, "render": render, "states": states}.get(cmd)
    if fn is None:
        print(__doc__)
        return 2
    errs = fn()
    for e in errs:
        print(e, file=sys.stderr)
    if cmd == "check" and not errs:
        print(f"rules: {len(load()['rules'])} rules, all linked")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
