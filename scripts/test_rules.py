"""Tests for scripts/rules.py: the rule-link check and the note renderer. No network."""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules  # noqa: E402

SHA = "0123456789abcdef0123456789abcdef01234567"


def rule(**over):
    r = {"id": "page-a", "file": "page.md", "heading": "Rule A", "text": "Do A.",
         "reason": {"repo": "o/meth", "number": 5, "state": "closed"},
         "implementation": [], "ai_enforced": True}
    r.update(over)
    return r


class Site:
    """A scratch repo with rules.json, page.md, and rules.md."""

    def __init__(self, rule_list, page="# Page\n\n## Rule A\n\nText of A.\n\n## Rule B\n\nText of B.\n",
                 not_rules=None, pages=None):
        self.root = tempfile.mkdtemp()
        if not_rules is None:
            used = {r.get("heading") for r in rule_list}
            not_rules = [{"file": "page.md", "heading": h, "why": "Not a rule."}
                         for h in ("Rule A", "Rule B") if h not in used]
        if pages is None:
            pages = {"page.md": {"rules": True}, "rules.md": {"rules": False, "why": "The index."}}
        self.write("rules.json", json.dumps({"repo": "o/meth", "pages": pages,
                                             "not_rules": not_rules, "rules": rule_list}))
        self.write("page.md", page)
        self.write("rules.md", f"# Rules\n\n{rules.INDEX_START}\n{rules.INDEX_END}\n")

    def write(self, rel, text):
        with open(os.path.join(self.root, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()

    def close(self):
        shutil.rmtree(self.root)


class RulesTest(unittest.TestCase):
    def site(self, *a, **kw):
        s = Site(*a, **kw)
        self.addCleanup(s.close)
        return s

    def rendered(self, rule_list):
        s = self.site(rule_list)
        self.assertEqual(rules.render(s.root), [])
        return s

    def test_render_then_check_passes(self):
        s = self.rendered([rule()])
        self.assertEqual(rules.check(s.root), [])
        self.assertIn("<!-- rule:page-a -->", s.read("page.md"))
        self.assertIn("[page-a](page.md#rule-page-a)", s.read("rules.md"))

    def test_render_is_idempotent(self):
        s = self.rendered([rule()])
        once = s.read("page.md")
        self.assertEqual(rules.render(s.root), [])
        self.assertEqual(s.read("page.md"), once)
        self.assertTrue(once.endswith("Text of B.\n"))

    def test_missing_reason_fails(self):
        for bad in (None, {}, {"repo": "o/meth", "number": "5", "state": "closed"},
                    {"repo": "o/meth", "number": 5, "state": "merged"}):
            r = rule()
            if bad is None:
                del r["reason"]
            else:
                r["reason"] = bad
            s = self.site([r])
            self.assertTrue(any("missing reason" in e for e in rules.check(s.root)), bad)

    def test_no_implementation_and_not_ai_enforced_fails(self):
        s = self.site([rule(ai_enforced=False)])
        self.assertTrue(any("neither an implementation nor the AI-enforced mark" in e
                            for e in rules.check(s.root)))

    def test_implementation_without_ai_mark_passes(self):
        impl = {"kind": "code", "repo": "o/swarm", "path": "x/y.py", "line": 3, "sha": SHA}
        s = self.rendered([rule(ai_enforced=False, implementation=[impl])])
        self.assertEqual(rules.check(s.root), [])
        page = s.read("page.md")
        self.assertIn(f"https://github.com/o/swarm/blob/{SHA}/x/y.py#L3", page)
        self.assertNotIn("AI-enforced", page)

    def test_pr_implementation_uses_merge_icon(self):
        impl = {"kind": "pr", "repo": "o/swarm", "number": 9}
        s = self.rendered([rule(implementation=[impl])])
        page = s.read("page.md")
        self.assertIn('class="rule-impl octicon-git-merge" href="https://github.com/o/swarm/pull/9"', page)
        self.assertIn(">swarm#9</a>", page)
        self.assertIn("AI-enforced", page)

    def test_bad_implementations_fail(self):
        for impl in ({"kind": "code", "repo": "o/swarm", "path": "a.py", "line": 1, "sha": "main"},
                     {"kind": "code", "repo": "o/swarm", "path": "a.py", "line": 0, "sha": SHA},
                     {"kind": "pr", "repo": "o/swarm"},
                     {"kind": "link", "repo": "o/swarm"}):
            s = self.site([rule(implementation=[impl])])
            self.assertNotEqual(rules.check(s.root), [], impl)

    def test_issue_state_picks_the_icon(self):
        s = self.rendered([rule(reason={"repo": "o/other", "number": 7, "state": "open"})])
        page = s.read("page.md")
        self.assertIn('class="rule-reason octicon-issue-opened" href="https://github.com/o/other/issues/7"', page)
        self.assertIn("Reason other#7", page)
        s = self.rendered([rule()])
        self.assertIn("octicon-issue-closed", s.read("page.md"))
        self.assertIn("Reason #5", s.read("page.md"))

    def test_missing_note_fails(self):
        s = self.site([rule()])
        self.assertTrue(any("has no note" in e for e in rules.check(s.root)))

    def test_stale_note_fails(self):
        s = self.rendered([rule()])
        data = json.loads(s.read("rules.json"))
        data["rules"][0]["reason"]["number"] = 6
        s.write("rules.json", json.dumps(data))
        errs = rules.check(s.root)
        self.assertTrue(any("is stale" in e for e in errs))
        self.assertTrue(any("rules.md" in e for e in errs))

    def test_unknown_note_fails(self):
        s = self.rendered([rule()])
        s.write("page.md", s.read("page.md").replace("rule:page-a", "rule:page-z"))
        self.assertTrue(any("page-z is not in rules.json" in e for e in rules.check(s.root)))

    def test_note_away_from_heading_fails(self):
        s = self.rendered([rule()])
        page = s.read("page.md")
        start, end = page.index("<!-- rule:"), page.index(rules.CLOSE) + len(rules.CLOSE) + 1
        moved = page[:start] + page[end:]
        moved = moved.replace("## Rule B\n", "## Rule B\n\n" + page[start:end])
        s.write("page.md", moved)
        self.assertTrue(any("not right under its heading" in e for e in rules.check(s.root)))

    def test_unclosed_note_fails(self):
        s = self.rendered([rule()])
        s.write("page.md", s.read("page.md").replace(rules.CLOSE, ""))
        self.assertTrue(any("no end marker" in e for e in rules.check(s.root)))

    def test_duplicate_id_fails(self):
        s = self.site([rule(), rule(heading="Rule B")])
        self.assertTrue(any("used twice" in e for e in rules.check(s.root)))

    def test_missing_heading_is_reported_by_render(self):
        s = self.site([rule(heading="Rule C")])
        self.assertTrue(any("is there 0 times" in e for e in rules.render(s.root)))

    def test_unknown_page_fails(self):
        s = self.site([rule(file="gone.md")])
        self.assertTrue(any("does not exist" in e for e in rules.check(s.root)))

    def test_new_heading_without_rule_fails(self):
        """A new section on a rule page must be in rules.json or in not_rules."""
        s = self.rendered([rule()])
        s.write("page.md", s.read("page.md") + "\n## Rule C\n\nAgents must do C.\n")
        self.assertTrue(any("heading 'Rule C' is not a rule" in e for e in rules.check(s.root)))
        s.write("page.md", s.read("page.md").replace("## Rule C", "#### Rule C"))
        self.assertTrue(any("heading 'Rule C' is not a rule" in e for e in rules.check(s.root)))

    def test_heading_in_code_fence_is_not_a_section(self):
        page = "# Page\n\n## Rule A\n\nA.\n\n```markdown\n## Rule A\n## Template part\n```\n\n## Rule B\n\nB.\n"
        s = self.site([rule()], page=page)
        self.assertEqual(rules.render(s.root), [])
        self.assertEqual(rules.check(s.root), [])
        out = s.read("page.md")
        self.assertEqual(out.count("<!-- rule:page-a -->"), 1)
        self.assertLess(out.index("<!-- rule:page-a -->"), out.index("```markdown"))

    def test_unclassified_page_fails(self):
        s = self.rendered([rule()])
        s.write("new.md", "# New\n\n## Must do X\n")
        os.makedirs(os.path.join(s.root, "sub"))
        s.write("sub/deep.md", "# Deep\n")
        errs = rules.check(s.root)
        self.assertTrue(any(e.startswith("new.md: page is not in") for e in errs))
        self.assertTrue(any(e.startswith(os.path.join("sub", "deep.md") + ": page is not in") for e in errs))

    def test_hidden_and_underscore_folders_are_not_pages(self):
        s = self.rendered([rule()])
        for d in (".github", "_includes"):
            os.makedirs(os.path.join(s.root, d))
            s.write(f"{d}/x.md", "# X\n")
        self.assertEqual(rules.check(s.root), [])

    def test_listed_page_that_does_not_exist_fails(self):
        pages = {"page.md": {"rules": True}, "rules.md": {"rules": False, "why": "x"},
                 "gone.md": {"rules": False, "why": "x"}}
        s = self.site([rule()], pages=pages)
        self.assertEqual(rules.render(s.root), [])
        self.assertTrue(any("gone.md does not exist" in e for e in rules.check(s.root)))

    def test_page_without_rules_needs_why(self):
        s = self.site([rule()], pages={"page.md": {"rules": True}, "rules.md": {"rules": False}})
        self.assertTrue(any("needs a 'why'" in e for e in rules.check(s.root)))

    def test_rule_on_page_without_rules_fails(self):
        pages = {"page.md": {"rules": False, "why": "x"}, "rules.md": {"rules": False, "why": "x"}}
        s = self.site([rule()], pages=pages, not_rules=[])
        self.assertEqual(rules.render(s.root), [])
        self.assertTrue(any("marked as a page without rules" in e for e in rules.check(s.root)))

    def test_stale_not_rules_entry_fails(self):
        nr = [{"file": "page.md", "heading": h, "why": "x"} for h in ("Rule B", "Gone")]
        s = self.site([rule()], not_rules=nr)
        self.assertEqual(rules.render(s.root), [])
        self.assertTrue(any("has no heading 'Gone'" in e for e in rules.check(s.root)))

    def test_not_rules_needs_why(self):
        s = self.site([rule()], not_rules=[{"file": "page.md", "heading": "Rule B"}])
        self.assertTrue(any("needs a file, a heading, and a why" in e for e in rules.check(s.root)))

    def test_heading_both_rule_and_not_rule_fails(self):
        nr = [{"file": "page.md", "heading": h, "why": "x"} for h in ("Rule A", "Rule B")]
        s = self.site([rule()], not_rules=nr)
        self.assertEqual(rules.render(s.root), [])
        self.assertTrue(any("both a rule and in not_rules" in e for e in rules.check(s.root)))

    def test_repo_rules_pass(self):
        """The real rules.json and pages of this repo pass the check."""
        self.assertEqual(rules.check(rules.ROOT), [])

    def test_repo_rules_are_ascii(self):
        with open(os.path.join(rules.ROOT, "rules.json"), encoding="utf-8") as f:
            self.assertTrue(f.read().isascii())


if __name__ == "__main__":
    unittest.main()
