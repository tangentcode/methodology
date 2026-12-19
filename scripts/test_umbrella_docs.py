"""Do not file umbrella or tracking issues: every issue on the board asks for a change.

methodology #401 and #410. No network.
"""
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADING = 'Umbrella and tracking issues'
ANCHOR = 'workflow.md#umbrella-and-tracking-issues'


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def section(name, marker, level='## '):
    """The text from a heading line up to the next heading at its level or higher."""
    text = read(name)
    start = text.index('\n%s%s\n' % (level, marker))
    ends = [text.find('\n' + h, start + 1) for h in ('## ', '### ')[:len(level) - 2]]
    ends = [e for e in ends if e != -1]
    return text[start:min(ends) if ends else len(text)]


class UmbrellaRuleTest(unittest.TestCase):
    def setUp(self):
        self.text = section('workflow.md', HEADING, '### ')

    def test_every_issue_asks_for_a_change(self):
        self.assertIn('Every issue on the board must ask for a concrete change.', self.text)
        self.assertIn('Do not file umbrella or tracking issues', self.text)

    def test_definition(self):
        self.assertIn('only tracks other tickets', self.text)

    def test_tracking_label_is_retired(self):
        self.assertIn('The `tracking` label is retired.', self.text)
        self.assertNotIn('adds the `tracking` label', self.text)
        self.assertNotIn('can stay in Backlog', self.text)

    def test_group_work_another_way(self):
        self.assertIn('use a milestone, a label, or a plan document', self.text)

    def test_split_into_actionable_issues(self):
        self.assertIn('write one issue for each concrete change', self.text)
        self.assertIn('native "blocked by" relationships', self.text)
        self.assertIn('](dependencies.md)', self.text)

    def test_close_an_umbrella_on_the_board(self):
        self.assertIn('does not keep an umbrella open in Backlog', self.text)
        self.assertIn('closes the umbrella as not planned', self.text)
        self.assertIn('does not write a brief for it', self.text)

    def test_no_worker_and_no_pull_request(self):
        self.assertIn('never gets a worker, a brief, or a pull request', self.text)
        self.assertIn('never has a closing link to an umbrella', self.text)

    def test_worker_that_gets_one_by_mistake(self):
        self.assertIn('does not call `needs_input`', self.text)
        self.assertIn('closes the pull request with no merge', self.text)

    def test_example_from_the_issues(self):
        for link in ('methodology/issues/410', 'methodology/issues/401',
                     'tangentcode/platform/issues/836', 'tangentcode/platform/pull/1099',
                     'tangentcode/platform/pull/1150'):
            self.assertIn(link, self.text)

    def test_section_stops_before_the_loop(self):
        self.assertNotIn('\n## The loop', self.text)


class UmbrellaLinksTest(unittest.TestCase):
    def test_definition_of_ready(self):
        text = section('workflow.md', 'Definition of ready')
        self.assertIn('It asks for a concrete change. It is not an umbrella', text)
        self.assertIn('](#umbrella-and-tracking-issues)', text)
        self.assertNotIn('`tracking` label', text)

    def test_manager_role(self):
        text = section('roles.md', 'Manager agent')
        self.assertIn('Does not file umbrella or tracking issues', text)
        self.assertIn('closes the umbrella', text)
        self.assertNotIn('`tracking` label', text)
        self.assertIn('](%s)' % ANCHOR, text)

    def test_worker_role(self):
        text = section('roles.md', 'Worker agents')
        self.assertIn('its issue is an umbrella', text)
        self.assertNotIn('`tracking` label', text)
        self.assertIn('](%s)' % ANCHOR, text)

    def test_label_is_not_listed(self):
        labels = section('adopting.md', '3. Make labels')
        self.assertNotIn('| `tracking` |', labels)
        self.assertIn('`tracking` labels are retired', labels)
        setup = read('board-manager-setup.md')
        self.assertIn('`parked`, and `blocked`.', setup)
        self.assertNotIn('`tracking` marks an umbrella', setup)

    def test_glossary(self):
        text = read('glossary.md')
        self.assertIn('**Umbrella issue** or **tracking issue.**', text)
        self.assertIn('Do not file one', text)
        self.assertIn('](%s)' % ANCHOR, text)

    def test_rule_index(self):
        with open(os.path.join(ROOT, 'rules.json'), encoding='utf-8') as f:
            rules = {r['id']: r for r in json.load(f)['rules']}
        r = rules['workflow-umbrella-issues']
        self.assertEqual((r['file'], r['heading']), ('workflow.md', HEADING))
        self.assertEqual(r['reason']['number'], 410)
        self.assertIn('do not file umbrella or tracking issues', r['text'])
        self.assertTrue(r['ai_enforced'])
        self.assertIn('workflow-umbrella-issues', read('rules.md'))


if __name__ == '__main__':
    unittest.main()
