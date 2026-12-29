"""One pull request can close several Active issues: every page says the same.

tangentswarm #988, methodology #441. No network.
"""
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR = '#one-pull-request-for-several-issues'
COUNT = 'The number of cards in Active equals'
COUNT_RULE = 'A pull request that closes several Active issues counts once for each of them.'
ONE = 'A pull request in a flow column belongs to exactly one Active issue'


def lines():
    """(place, text) for each line of each page at the top level."""
    for path in sorted(glob.glob(os.path.join(ROOT, '*.md'))):
        with open(path, encoding='utf-8') as f:
            for n, text in enumerate(f, 1):
                yield '%s:%d' % (os.path.basename(path), n), text


def pages(found):
    return {place.split(':')[0] for place, _ in found}


class CombinedPullRequestTest(unittest.TestCase):
    def test_no_page_keeps_the_extra_issues_in_backlog(self):
        old = re.compile(r'only one of those issues is in Active|others stay in Backlog', re.I)
        self.assertEqual([place for place, text in lines() if old.search(text)], [])

    def test_each_active_count_counts_per_issue(self):
        found = [(p, t) for p, t in lines() if COUNT in t]
        self.assertEqual(pages(found), {'adopting.md', 'glossary.md', 'workflow.md'})
        for place, text in found:
            with self.subTest(place):
                self.assertIn(COUNT_RULE, text)
                self.assertIn(ANCHOR, text)

    def test_each_one_active_issue_rule_names_the_exception(self):
        found = [(p, t) for p, t in lines() if ONE in t]
        self.assertEqual(pages(found), {'adopting.md', 'glossary.md', 'workflow.md'})
        for place, text in found:
            with self.subTest(place):
                self.assertTrue(ANCHOR in text or 'There are two exceptions.' in text)

    def test_labels_and_working_agreements_link_to_the_rule(self):
        for start in ('- If one pull request fixes more than one issue',
                      '- One worker, one change, one branch, one pull request.'):
            with self.subTest(start):
                found = [t for _, t in lines() if t.startswith(start)]
                self.assertEqual(len(found), 1)
                self.assertIn(ANCHOR, found[0])

    def test_a_work2_issue_stays_in_inbox(self):
        found = [t for _, t in lines() if re.search(r'all of (the|those) issues.* in Active|All of them are in Active', t)]
        self.assertGreaterEqual(len(found), 5)
        for text in found:
            self.assertIn('except an issue with the `work2` label, which stays in Inbox', text)


if __name__ == '__main__':
    unittest.main()
