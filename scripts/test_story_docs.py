"""Story tickets and headline-driven design: the announcement comes first.

methodology #79. No network.
"""
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADING = 'Story tickets and headline-driven design'
ANCHOR = 'workflow.md#story-tickets-and-headline-driven-design'
CORE_PAGES = ('workflow.md', 'glossary.md', 'README.md')
PRODUCT_NAMES = ('Minneron', 'Minavo')


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def section(name, marker, level):
    """The text from a heading line up to the next heading at its level or higher."""
    text = read(name)
    start = text.index('\n%s%s\n' % (level, marker))
    ends = [text.find('\n' + '#' * n + ' ', start + 1) for n in range(2, len(level))]
    ends = [e for e in ends if e != -1]
    return text[start:min(ends) if ends else len(text)]


class StoryTicketRuleTest(unittest.TestCase):
    def setUp(self):
        self.text = section('workflow.md', HEADING, '### ')

    def test_headline_driven_design(self):
        self.assertIn('headline-driven design', self.text)
        self.assertIn('press-release-driven design', self.text)
        self.assertIn('Write the customer story first.', self.text)

    def test_story_label_flags_user_facing_tickets(self):
        self.assertIn('Not every ticket is user-facing.', self.text)
        self.assertIn('It has the `story` label.', self.text)
        self.assertIn('Only a story ticket gets an announcement.', self.text)

    def test_three_documents(self):
        for doc in ('The issue:', 'The announcement:', 'The pull request:'):
            self.assertIn(doc, self.text)

    def test_author_writes_announcement_first(self):
        self.assertIn('The author of the issue writes the announcement', self.text)
        self.assertIn('before a worker starts', self.text)
        self.assertIn('style guide', self.text)
        self.assertIn('editor bot', self.text)

    def test_announcement_lives_outside_the_board(self):
        self.assertIn('Announcements are not issues.', self.text)
        self.assertIn('feed or a blog', self.text)
        self.assertIn('](team-conventions.md#announcements)', self.text)

    def test_release_swaps_mockup_for_screenshot(self):
        self.assertIn('reaches production', self.text)
        self.assertIn('replaces the mockup in the announcement with a real screenshot', self.text)
        self.assertIn('](review.md#screenshots-from-a-preview-of-the-real-app)', self.text)

    def test_human_confirms_each_post(self):
        self.assertIn('draft-and-confirm path', self.text)
        self.assertIn('An agent does not post on its own.', self.text)

    def test_other_tickets_need_no_announcement(self):
        self.assertIn('A ticket without the `story` label needs no announcement.', self.text)

    def test_story_label_is_expected(self):
        labels = section('workflow.md', 'Milestones and labels', '## ')
        self.assertIn('and the `story` label', labels)

    def test_artifact_and_glossary_link_the_rule(self):
        artifacts = section('workflow.md', 'Artifacts', '## ')
        self.assertIn('- **Announcement.**', artifacts)
        glossary = read('glossary.md')
        for term in ('**Announcement.**', '**Headline-driven design.**', '**Story ticket.**'):
            line = [l for l in glossary.splitlines() if l.startswith(term)]
            self.assertEqual(len(line), 1, term)
            self.assertIn('](%s)' % ANCHOR, line[0])

    def test_core_pages_name_no_product(self):
        for name in CORE_PAGES:
            for product in PRODUCT_NAMES:
                self.assertNotIn(product, read(name), '%s names %s' % (name, product))


class AnnouncementConventionTest(unittest.TestCase):
    def test_team_conventions_name_the_home(self):
        text = section('team-conventions.md', 'Announcements', '## ')
        self.assertIn('Announcements live in Minneron.', text)
        self.assertIn('Their own GitHub repository backs them.', text)
        self.assertIn('not built yet', text)
        self.assertIn('](%s)' % ANCHOR, text)


class StoryRulesIndexTest(unittest.TestCase):
    def test_rules_json(self):
        rules = {r['id']: r for r in json.loads(read('rules.json'))['rules']}
        for rid, page, heading in (
                ('workflow-story-tickets', 'workflow.md', HEADING),
                ('tc-announcements', 'team-conventions.md', 'Announcements')):
            rule = rules[rid]
            self.assertEqual(rule['file'], page)
            self.assertEqual(rule['heading'], heading)
            self.assertEqual(rule['reason']['number'], 79)
            self.assertTrue(rule['ai_enforced'])


if __name__ == '__main__':
    unittest.main()
