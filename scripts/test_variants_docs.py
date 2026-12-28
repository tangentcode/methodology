"""Variants list for parser, tree, and media changes, with the edit sequences row.

methodology #140 and #430. No network.
"""
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROWS = (
    'Nested or grouped',
    'Many',
    'Empty and edge',
    'Unicode and bad input',
    'Undo and redo',
    'Edit sequences',
)


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def between(text, start, end):
    begin = text.index(start)
    return text[begin:text.index(end, begin + len(start))]


def line_with(text, start):
    lines = [l for l in text.splitlines() if l.startswith(start)]
    assert len(lines) == 1, '%d lines start with %r' % (len(lines), start)
    return lines[0]


class VariantsSectionTest(unittest.TestCase):
    def setUp(self):
        self.text = between(read('briefs.md'),
                            '\n## Variants for parser, tree, and media changes\n', '\n## ')
        self.row = line_with(self.text, '6. ')

    def test_all_rows_in_order(self):
        for n, name in enumerate(ROWS, 1):
            self.assertIn('\n%d. **%s.**' % (n, name), self.text)
        self.assertNotIn('\n%d. ' % (len(ROWS) + 1), self.text)

    def test_edit_sequences_scope(self):
        self.assertIn('timeline, outline, or media editing', self.row)

    def test_edit_sequences_names_each_edit_and_both_orders(self):
        self.assertIn('the same line, clip, or stream', self.row)
        self.assertIn('(cut, restore, split, join, delete a stream, undo and redo)', self.row)
        self.assertIn('in both orders', self.row)

    def test_edit_sequences_expected_state(self):
        self.assertIn('must match the state from the same edits done in one step', self.row)
        self.assertIn('including hidden or cut-out parts and linked video', self.row)

    def test_worker_tests_and_names_each_sequence(self):
        self.assertIn('a test for each sequence that applies, and names each sequence'
                      ' with its test', self.text)

    def test_records_the_issues(self):
        for n in (140, 430):
            self.assertIn('[methodology #%d](https://github.com/tangentcode/methodology/issues/%d)'
                          % (n, n), self.text)


class VariantsTemplateTest(unittest.TestCase):
    def setUp(self):
        self.block = between(read('briefs.md'), '\n## Variants\n', '\n## Port parity\n')

    def test_same_rows_as_the_rule(self):
        for n, name in enumerate(ROWS, 1):
            self.assertIn('\n%d. %s' % (n, name), self.block)
        self.assertNotIn('\n%d. ' % (len(ROWS) + 1), self.block)

    def test_edit_sequences_row(self):
        row = ' '.join(self.block[self.block.index('\n6. '):].split())
        self.assertIn('(cut, restore, split, join, delete a stream, undo and redo), in both orders',
                      row)
        self.assertIn('the state matches the same edits done in one step', row)
        self.assertIn('"does not apply" and why', row)
        self.assertIn('add a test for each sequence that applies, and name each sequence', row)


class VariantsGlossaryTest(unittest.TestCase):
    def test_entry_names_each_row(self):
        entry = line_with(read('glossary.md'), '**Variant list.**').lower()
        for name in ROWS:
            self.assertIn(name.lower(), entry)


if __name__ == '__main__':
    unittest.main()
