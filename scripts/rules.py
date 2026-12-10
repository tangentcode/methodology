#!/usr/bin/env python3
"""Check and render the rule notes: every methodology rule links its reason and implementation.

rules.json is the one source. Its 'pages' say which Markdown pages hold rules, and
'not_rules' lists, with a reason, each section heading of a rule page that is not a rule
(a template, a diagram, or a part of a larger rule). Each rule has an id, the page and heading it belongs to,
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
                             implementation nor ai_enforced, a note that is missing,
                             stale, or unknown, a page that rules.json does not classify,
                             or a section heading of a rule page that is neither a rule
                             nor in not_rules with a reason. No network.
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


CODE_SPAN_RE = re.compile(r"(`+)(.+?)\1")


def md_cell(text):
    """One table cell of Markdown. A '|' is escaped. A '<' or '>' outside a code span is
    written as an entity: kramdown reads a bare '<branch>' as an HTML tag, and then the
    links after it in the table stay raw Markdown."""
    out, pos = [], 0
    for m in CODE_SPAN_RE.finditer(text):
        out.append(text[pos:m.start()].replace("<", "&lt;").replace(">", "&gt;"))
        out.append(m.group(0))
        pos = m.end()
    out.append(text[pos:].replace("<", "&lt;").replace(">", "&gt;"))
    return "".join(out).replace("|", "\\|")


def index_lines(data):
    """The rules.md table, with one blank line before and after it. kramdown reads a table
    that touches the marker comments as a paragraph of pipes."""
    home = data["repo"]
    out = ["", "| Id | Rule | Reason | Implementation | AI-enforced |", "|---|---|---|---|---|"]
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
    return out + [""]


def validate(data):
    """Problems in rules.json itself, as strings."""
    errs = []
    if not REPO_RE.match(str(data.get("repo", ""))):
        errs.append("rules.json: 'repo' must be OWNER/NAME")
    page_map = data.get("pages")
    if not isinstance(page_map, dict):
        errs.append("rules.json: 'pages' must map each page to {\"rules\": true} or "
                    "{\"rules\": false, \"why\": ...}")
        page_map = {}
    for rel, info in page_map.items():
        if not isinstance(info, dict) or not isinstance(info.get("rules"), bool):
            errs.append(f"pages: {rel}: 'rules' must be true or false")
        elif not info["rules"] and not str(info.get("why", "")).strip():
            errs.append(f"pages: {rel}: a page without rules needs a 'why'")
    for i, ex in enumerate(data.get("not_rules", [])):
        if not isinstance(ex, dict) or not all(isinstance(ex.get(k), str) and ex[k].strip()
                                               for k in ("file", "heading", "why")):
            errs.append(f"not_rules #{i}: needs a file, a heading, and a why")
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


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")


def is_heading(line, heading):
    m = HEADING_RE.match(line)
    return m is not None and m.group(2) == heading


def headings(lines):
    """[(line index, text)] of the section headings (level 2 to 6) of a page. A heading in a
    code fence, such as a template, is not a section of the page."""
    out, fence = [], None
    for i, line in enumerate(lines):
        f = FENCE_RE.match(line)
        if f:
            mark = f.group(1)
            if fence is None:
                fence = mark
            elif mark[0] == fence[0] and len(mark) >= len(fence):
                fence = None
            continue
        m = HEADING_RE.match(line) if fence is None else None
        if m and len(m.group(1)) >= 2:
            out.append((i, m.group(2)))
    return out


SKIP_DIRS = {"vendor", "node_modules"}


def pages(root):
    """Every Markdown page of the repo, outside hidden, underscore, and vendor folders."""
    out = []
    for sub, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith((".", "_")) and d not in SKIP_DIRS]
        out += [os.path.relpath(os.path.join(sub, f), root) for f in files if f.endswith(".md")]
    return sorted(out)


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
    all_pages = pages(root)
    for rid, rule in by_id.items():
        if rid not in placed and rule["file"] in all_pages:
            errs.append(f"{rule['file']}: rule {rid} has no note under '{rule['heading']}'; "
                        "run scripts/rules.py render")
        elif rule["file"] not in all_pages:
            errs.append(f"rule {rid}: page {rule['file']} does not exist")
    errs += coverage(root, data)
    try:
        idx = read(root, INDEX)
        s, e = idx.index(INDEX_START), idx.index(INDEX_END)
        if idx[s + 1:e] != index_lines(data):
            errs.append(f"{INDEX}: the rule table is stale; run scripts/rules.py render")
    except (OSError, ValueError):
        errs.append(f"{INDEX}: needs the {INDEX_START} and {INDEX_END} markers")
    return errs


def coverage(root, data):
    """Every page is classified, and every section heading of a rule page is a rule or is in
    not_rules with a reason. Then a new rule cannot skip rules.json."""
    errs = []
    all_pages = pages(root)
    page_map = data["pages"]
    for rel in all_pages:
        if rel not in page_map:
            errs.append(f"{rel}: page is not in the 'pages' of rules.json; "
                        "say if it holds rules")
    for rel in page_map:
        if rel not in all_pages:
            errs.append(f"pages: {rel} does not exist")
    rule_pages = {rel for rel, info in page_map.items() if info["rules"] and rel in all_pages}
    rules_at = {}
    for rule in data["rules"]:
        rules_at.setdefault(rule["file"], set()).add(rule["heading"])
        if rule["file"] in page_map and not page_map[rule["file"]]["rules"]:
            errs.append(f"rule {rule['id']}: page {rule['file']} is marked as a page without rules")
    skip_at = {}
    for ex in data.get("not_rules", []):
        skip_at.setdefault(ex["file"], set()).add(ex["heading"])
        if ex["file"] not in rule_pages:
            errs.append(f"not_rules: {ex['file']} is not a rule page")
    for rel in sorted(rule_pages):
        found = [h for _, h in headings(read(root, rel))]
        rule_h, skip_h = rules_at.get(rel, set()), skip_at.get(rel, set())
        for h in found:
            if h in rule_h and h in skip_h:
                errs.append(f"{rel}: heading '{h}' is both a rule and in not_rules")
            elif h not in rule_h and h not in skip_h:
                errs.append(f"{rel}: heading '{h}' is not a rule in rules.json and not in "
                            "not_rules; add the rule with its reason, or say why it is not a rule")
            if h in rule_h and found.count(h) > 1:
                errs.append(f"{rel}: rule heading '{h}' is there {found.count(h)} times")
        for h in sorted(skip_h - set(found)):
            errs.append(f"not_rules: {rel} has no heading '{h}'")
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
            at = [i for i, h in headings(lines) if h == rule["heading"]]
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
