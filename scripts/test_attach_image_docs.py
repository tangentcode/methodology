"""The image-attachment section of tooling.md, and the pointers to it. No network."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADING = 'Attach an image with no browser'
ANCHOR = 'tooling.md#attach-an-image-with-no-browser'


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def section():
    """The text of the section, up to the next heading of the same level."""
    text = read('tooling.md')
    start = text.index('\n## %s\n' % HEADING)
    end = text.index('\n## ', start + 1)
    return text[start:end]


class AttachImageDocsTest(unittest.TestCase):
    def test_anchor_matches_the_heading(self):
        slug = re.sub(r'[^a-z0-9 -]', '', HEADING.lower()).replace(' ', '-')
        self.assertEqual(ANCHOR, 'tooling.md#' + slug)
        self.assertEqual(read('tooling.md').count('\n## %s\n' % HEADING), 1)

    def test_section_gives_both_methods(self):
        text = section()
        self.assertIn('https://uploads.github.com/user-attachments/assets?', text)
        self.assertIn('https://github.com/user-attachments/assets/<uuid>', text)
        self.assertIn('git push origin $COMMIT:refs/heads/swarm-shots', text)
        self.assertIn('/blob/swarm-shots/', text)
        self.assertIn('?raw=true', text)

    def test_section_says_what_the_gate_accepts(self):
        text = section()
        self.assertIn('accepts only', text)
        self.assertIn('relative file name', text)
        self.assertIn('outside image host', text)

    def test_plumbing_does_not_touch_the_real_index(self):
        text = section()
        self.assertLess(text.index('export GIT_INDEX_FILE='), text.index('git read-tree'))
        self.assertLess(text.index('git update-index'), text.index('unset GIT_INDEX_FILE'))

    def test_screenshot_pages_link_to_the_section(self):
        for page in ('review.md', 'adopting.md', 'workflow.md'):
            self.assertIn('](%s)' % ANCHOR, read(page), page)

    def test_brief_template_names_the_section(self):
        self.assertIn('see tooling.md, %s' % HEADING, read('briefs.md'))


if __name__ == '__main__':
    unittest.main()
