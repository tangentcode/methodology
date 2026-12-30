"""Board columns stay in left-to-right progression order.

methodology #432. No network.
"""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADING = 'Keep the columns in progression order'
LINK = 'workflow.md#keep-the-columns-in-progression-order'
EXAMPLE = ('Inbox -> Triage -> Discuss -> Backlog -> Active -> In Progress -> '
           'Auto Review -> Human Review -> Pre-Merge -> Merge Queue -> '
           'Merging -> Ready -> Done')
SIDE = ['Needs Input', 'Blocked', 'Parked', 'Deferred', 'Canceled']


def expected_order():
    main = EXAMPLE.split(' -> ')
    main.insert(main.index('Human Review'), 'Staging')
    return main + SIDE


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def rule():
    text = read('workflow.md')
    start = text.index('\n### %s\n' % HEADING)
    return text[start:text.index('\n### ', start + 1)]


def table_columns(name, header):
    """The first cell of each row of the table that starts with header."""
    lines = [line.strip() for line in read(name).split('\n')]
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    names = []
    for line in lines[start + 2:]:
        if not line.startswith('|'):
            break
        names.append(line.split('|')[1].strip())
    return names


class ColumnOrderTest(unittest.TestCase):
    def assert_in_order(self, names):
        order = expected_order()
        self.assertGreater(len(names), 10)
        self.assertEqual(names, sorted(names, key=order.index))

    def test_rule_covers_each_change_and_each_place(self):
        text = rule()
        self.assertIn('from left to right', text)
        self.assertIn('add, rename, or remove a column', text)
        self.assertIn('Status field in the GitHub Project', text)
        self.assertIn('Kanban view and the Table view', text)

    def test_example_sequence(self):
        self.assertIn('`%s`' % EXAMPLE, rule())

    def test_side_states_are_one_group(self):
        text = rule()
        self.assertIn('Needs Input, Blocked, Deferred, and Canceled', text)
        self.assertIn('Do not put them between the steps', text)

    def test_reorder_keeps_the_option_ids(self):
        self.assertIn('Include the `id` of each existing option', rule())

    def test_column_tables_follow_the_rule(self):
        for name, header in (('workflow.md', '| Column | Holds |'),
                             ('adopting.md', '| Column | Put a card'),
                             ('board-manager-setup.md', '| Column | Meaning |')):
            with self.subTest(name):
                self.assert_in_order(table_columns(name, header))

    def test_each_side_state_of_the_rule_has_a_row(self):
        """tangentswarm #1012: Deferred is a hold column on every board."""
        columns = table_columns('workflow.md', '| Column | Holds |')
        for name in ('Needs Input', 'Blocked', 'Deferred', 'Canceled'):
            with self.subTest(name):
                self.assertIn(name, columns)

    def test_setup_list_matches_its_table(self):
        text = read('board-manager-setup.md')
        found = re.search(r'with these options, in this sequence: (.*?)\.', text)
        names = re.split(r', (?:and )?', found.group(1))
        self.assertEqual(
            names, table_columns('board-manager-setup.md', '| Column | Meaning |'))

    def test_discuss_text_agrees_with_the_order(self):
        self.assertIn('Discuss is after Triage and before Backlog',
                      read('workflow.md'))

    def test_setup_pages_link_the_rule(self):
        for name in ('adopting.md', 'board-manager-setup.md'):
            with self.subTest(name):
                self.assertIn('](%s)' % LINK, read(name))

    def test_rule_is_in_the_index(self):
        rules = {r['id']: r for r in json.loads(read('rules.json'))['rules']}
        entry = rules['workflow-column-order']
        self.assertEqual(entry['heading'], HEADING)
        self.assertEqual(entry['reason']['number'], 432)


if __name__ == '__main__':
    unittest.main()
