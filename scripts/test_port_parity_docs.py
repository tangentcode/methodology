"""Port parity checklist for ports to another language or runtime.

methodology #421. No network.
"""
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADING = 'Port parity checklist'
ANCHOR = 'briefs.md#port-parity-checklist'
TC_HEADING = 'Platform port parity'
TC_ANCHOR = 'team-conventions.md#platform-port-parity'
ITEMS = (
    'Working directory.',
    'Settings.',
    'Scopes of nested calls.',
    'Runtime and libraries.',
    'Operating-system cleanup.',
    'Retirement and launchers.',
    'Deleted tests.',
    'One test for each item.',
)
# Platform names that only the team page may use.
PLATFORM_NAMES = ('api/ts', 'tcode-server.py', 'BLUEPRINTS', '.nvmrc', 'sqlite3',
                  'start.mjs', 'TypeScript', 'Python')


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


def numbered(text, items):
    """Each item is a numbered bold line, in order 1..n."""
    for n, item in enumerate(items, 1):
        yield n, item, '\n%d. **%s**' % (n, item) in text


class BriefsPortParityTest(unittest.TestCase):
    def setUp(self):
        self.text = section('briefs.md', HEADING, '## ')

    def test_records_the_issue(self):
        self.assertIn('[methodology #421](https://github.com/tangentcode/methodology/issues/421)',
                      self.text)

    def test_defines_a_port(self):
        self.assertIn('A change is a port when it moves a module, route, or service'
                      ' from one language or runtime to another', self.text)

    def test_all_items_in_order(self):
        for n, item, found in numbered(self.text, ITEMS):
            self.assertTrue(found, 'item %d %s' % (n, item))
        self.assertNotIn('\n%d. ' % (len(ITEMS) + 1), self.text)

    def test_named_class_details(self):
        for phrase in ('changed its directory at start',
                       'not only from the process environment',
                       'including legacy keys',
                       'minimum supported runtime version',
                       'integer size, busy timeout, quoting, and column names for empty results',
                       'child processes stop when the worker stops',
                       'also when an old configuration still lists it',
                       'Each development launcher',
                       'Never delete coverage.',
                       'documented launch command'):
            self.assertIn(phrase, self.text)

    def test_worker_answers_each_item(self):
        self.assertIn('one line for each item: the test that covers it, or "does not apply"'
                      ' with the reason', self.text)
        self.assertIn('An item without a test or a reason is not addressed.', self.text)

    def test_manager_checks_in_ready(self):
        self.assertIn('The manager agent checks this list before it approves the change in Ready.',
                      self.text)
        self.assertIn('back to In Progress with the missing items', self.text)

    def test_links_team_page(self):
        self.assertIn('](%s)' % TC_ANCHOR, self.text)

    def test_core_section_names_no_platform_path(self):
        for name in PLATFORM_NAMES:
            self.assertNotIn(name, self.text, 'briefs.md names %s' % name)


class BriefTemplateTest(unittest.TestCase):
    def test_contents_list_names_port_parity(self):
        contents = section('briefs.md', 'The contents of a brief', '## ')
        self.assertIn('- **Port parity.**', contents)
        self.assertIn('](#port-parity-checklist)', contents)

    def test_template_has_port_parity_section(self):
        text = read('briefs.md')
        template = text[text.index('\n## Template\n'):text.index('\n## How to send findings\n')]
        start = template.index('\n## Port parity\n')
        end = template.index('\n## Tests\n')
        self.assertLess(template.index('\n## Variants\n'), start)
        block = template[start:end]
        self.assertIn('Delete this section for other changes.', block)
        for n in range(1, len(ITEMS) + 1):
            self.assertIn('\n%d. ' % n, block)
        self.assertIn('"does not apply" and the reason', block)


class PlatformPortParityTest(unittest.TestCase):
    def setUp(self):
        self.text = section('team-conventions.md', TC_HEADING, '## ')

    def test_links_the_generic_rule(self):
        self.assertIn('](%s)' % ANCHOR, self.text)
        self.assertIn('Python blueprint or route to the TypeScript backend in `api/ts`',
                      self.text)

    def test_agents_md_and_briefs(self):
        self.assertIn('The platform AGENTS.md has a "Port parity checklist" section', self.text)
        self.assertIn('`## Port parity` section', self.text)

    def test_same_items_as_briefs(self):
        for n, item, found in numbered(self.text, ITEMS):
            self.assertTrue(found, 'item %d %s' % (n, item))

    def test_platform_details_from_the_issue(self):
        for phrase in ('`tcode-server.py` changes into `app/<APP>`',
                       '`FS_ROOT`',
                       '`app/<APP>/.env` and `.env.local`',
                       '`process.env`',
                       '`files:write`',
                       '`.nvmrc`',
                       'Python `sqlite3`',
                       '2^53',
                       'busy timeout',
                       'double-quoted strings',
                       'column names for empty results',
                       '`BLUEPRINTS`',
                       '`dkr`',
                       '`APP=mn node api/ts/start.mjs`, from the checkout root'):
            self.assertIn(phrase, self.text)


class GlossaryTest(unittest.TestCase):
    def test_glossary_entry(self):
        lines = [l for l in read('glossary.md').splitlines()
                 if l.startswith('**Port parity checklist.**')]
        self.assertEqual(len(lines), 1)
        self.assertIn('](%s)' % ANCHOR, lines[0])

    def test_glossary_order(self):
        text = read('glossary.md')
        self.assertLess(text.index('**Pending.**'), text.index('**Port parity checklist.**'))
        self.assertLess(text.index('**Port parity checklist.**'), text.index('**Pre-staging.**'))


class PortParityRulesIndexTest(unittest.TestCase):
    def test_rules_json(self):
        rules = {r['id']: r for r in json.loads(read('rules.json'))['rules']}
        for rid, page, heading in (
                ('briefs-port-parity', 'briefs.md', HEADING),
                ('tc-platform-port-parity', 'team-conventions.md', TC_HEADING)):
            rule = rules[rid]
            self.assertEqual(rule['file'], page)
            self.assertEqual(rule['heading'], heading)
            self.assertEqual(rule['reason']['number'], 421)
            self.assertTrue(rule['ai_enforced'])
            self.assertIn('<!-- rule:%s -->' % rid, read(page))
            self.assertIn('id="rule-%s"' % rid, read(page))


if __name__ == '__main__':
    unittest.main()
