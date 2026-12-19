"""A worker that waits on unfinished work goes to Blocked, not Needs Input.

methodology #399. No network.
"""
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADING = 'A worker that finds an unbuilt dependency'
ANCHOR = 'dependencies.md#a-worker-that-finds-an-unbuilt-dependency'


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def section(name, heading):
    """The text of a section, up to the next heading of the same level."""
    text = read(name)
    start = text.index('\n## %s\n' % heading)
    end = text.index('\n## ', start + 1)
    return text[start:end]


class UnbuiltDependencyTest(unittest.TestCase):
    def test_worker_does_not_ask(self):
        text = section('dependencies.md', HEADING)
        self.assertIn('does not call `needs_input`', text)
        self.assertIn('does not ask how to continue', text)
        self.assertIn('straight to Blocked', text)
        self.assertIn('methodology/issues/399', text)

    def test_problem_outside_scope_is_a_blocker(self):
        text = section('dependencies.md', HEADING)
        self.assertIn('outside its scope', text)
        self.assertIn('test harness', text)
        self.assertIn('that ticket is the blocker', text)

    def test_examples_from_the_issue(self):
        text = section('dependencies.md', HEADING)
        for n in ('issues/1054', 'pull/1072', 'issues/1053', 'pull/1058',
                  'issues/1064', 'pull/1081', 'issues/1142'):
            self.assertIn('tangentcode/platform/' + n, text)

    def test_needs_input_only_for_a_person(self):
        text = section('dependencies.md', HEADING)
        self.assertIn('calls `needs_input` only when a person must decide', text)
        self.assertIn('A ticket that did not land is never such a question.', text)

    def test_worker_role_links_the_rule(self):
        text = section('roles.md', 'Worker agents')
        self.assertIn('goes to Blocked, not to Needs Input', text)
        self.assertIn('](%s)' % ANCHOR, text)

    def test_brief_template_tells_the_worker(self):
        text = read('briefs.md')
        self.assertIn('do not call needs_input', text)
        self.assertIn('The card goes to Blocked', text)
        self.assertIn('dependencies.md, %s' % HEADING, text)

    def test_rule_text_says_no_question(self):
        with open(os.path.join(ROOT, 'rules.json'), encoding='utf-8') as f:
            rules = {r['id']: r for r in json.load(f)['rules']}
        text = rules['dependencies-unbuilt-dependency']['text']
        self.assertIn('without a question', text)
        self.assertIn('Blocked, not to Needs Input', text)


if __name__ == '__main__':
    unittest.main()
