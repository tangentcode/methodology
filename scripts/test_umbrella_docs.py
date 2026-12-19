"""An umbrella or tracking issue never gets a worker or a pull request.

methodology #401. No network.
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

    def test_definition(self):
        self.assertIn('only tracks other tickets', self.text)
        self.assertIn('the `tracking` label, or when it has open native sub-issues', self.text)

    def test_no_worker_and_no_pull_request(self):
        self.assertIn('never gets a worker or a pull request', self.text)
        self.assertIn('skip each umbrella, in every column', self.text)
        self.assertIn('does not write a brief for it', self.text)

    def test_card_never_in_a_flow_column(self):
        self.assertIn('never goes to Active, In Progress', self.text)

    def test_no_closing_link(self):
        self.assertIn('never has a closing link to an umbrella', self.text)
        self.assertIn('`Part of #N`', self.text)

    def test_own_work_becomes_a_child(self):
        self.assertIn('work of its own, that work goes into a new child issue', self.text)

    def test_closing_the_umbrella(self):
        self.assertIn('When each child is closed, the manager agent closes the umbrella', self.text)

    def test_worker_that_gets_one_by_mistake(self):
        self.assertIn('does not call `needs_input`', self.text)
        self.assertIn('closes the pull request with no merge and keeps the issue open', self.text)

    def test_example_from_the_issue(self):
        self.assertIn('methodology/issues/401', self.text)
        self.assertIn('tangentcode/platform/issues/836', self.text)
        self.assertIn('tangentcode/platform/pull/1099', self.text)

    def test_section_stops_before_the_loop(self):
        self.assertNotIn('\n## The loop', self.text)


class UmbrellaLinksTest(unittest.TestCase):
    def test_definition_of_ready(self):
        text = section('workflow.md', 'Definition of ready')
        self.assertIn('It is not an umbrella.', text)
        self.assertIn('](#umbrella-and-tracking-issues)', text)

    def test_manager_role(self):
        text = section('roles.md', 'Manager agent')
        self.assertIn('Marks each umbrella issue at triage time', text)
        self.assertIn('](%s)' % ANCHOR, text)

    def test_worker_role(self):
        text = section('roles.md', 'Worker agents')
        self.assertIn('its issue is an umbrella', text)
        self.assertIn('](%s)' % ANCHOR, text)

    def test_label_is_listed(self):
        self.assertIn('| `tracking` |', section('adopting.md', '3. Make labels'))
        self.assertIn('`blocked`, and `tracking`.', read('board-manager-setup.md'))

    def test_glossary(self):
        text = read('glossary.md')
        self.assertIn('**Umbrella issue** or **tracking issue.**', text)
        self.assertIn('](%s)' % ANCHOR, text)

    def test_rule_index(self):
        with open(os.path.join(ROOT, 'rules.json'), encoding='utf-8') as f:
            rules = {r['id']: r for r in json.load(f)['rules']}
        r = rules['workflow-umbrella-issues']
        self.assertEqual((r['file'], r['heading']), ('workflow.md', HEADING))
        self.assertEqual(r['reason']['number'], 401)
        self.assertTrue(r['ai_enforced'])
        self.assertIn('workflow-umbrella-issues', read('rules.md'))


if __name__ == '__main__':
    unittest.main()
