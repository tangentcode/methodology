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

    def __init__(self, rule_list, page="# Page\n\n## Rule A\n\nText of A.\n\n## Rule B\n\nText of B.\n"):
        self.root = tempfile.mkdtemp()
        self.write("rules.json", json.dumps({"repo": "o/meth", "rules": rule_list}))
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

    def test_repo_rules_pass(self):
        """The real rules.json and pages of this repo pass the check."""
        self.assertEqual(rules.check(rules.ROOT), [])

    def test_repo_rules_are_ascii(self):
        with open(os.path.join(rules.ROOT, "rules.json"), encoding="utf-8") as f:
            self.assertTrue(f.read().isascii())


if __name__ == "__main__":
    unittest.main()
