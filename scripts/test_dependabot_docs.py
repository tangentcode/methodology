"""A Dependabot pull request needs no closing link.

methodology #385. No network.
"""
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SENTENCE = ('A Dependabot pull request needs no closing link. The author decides '
            '(`dependabot[bot]`). Every other step is the normal flow.')


def lines_with(name, needle):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return [line for line in f if needle in line]


class DependabotExemptionTest(unittest.TestCase):
    def test_workflow_pull_request_definition(self):
        lines = lines_with('workflow.md', '- **Pull request.**')
        self.assertEqual(len(lines), 1)
        self.assertIn(SENTENCE, lines[0])

    def test_workflow_coordinator_opens_pull_request(self):
        lines = lines_with('workflow.md', 'When the coordinator starts a worker')
        self.assertEqual(len(lines), 1)
        self.assertIn(SENTENCE, lines[0])

    def test_adopting_checklist(self):
        lines = lines_with('adopting.md', 'When a pull request opens, give it a closing link')
        self.assertEqual(len(lines), 1)
        self.assertIn(SENTENCE, lines[0])

    def test_only_dependabot_is_exempt(self):
        for name in ('workflow.md', 'adopting.md'):
            for line in lines_with(name, 'needs no closing link'):
                self.assertIn(SENTENCE, line)


if __name__ == '__main__':
    unittest.main()
