"""Swarm-triggered local deploys are documented, and no doc points at implish PR #7.

methodology #408, tangentswarm #689. No network.
"""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR = 'tooling.md#swarm-triggered-local-deploys'


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


def section(name, marker, level='## '):
    """The text from a heading line up to the next heading at its level or higher."""
    text = read(name)
    start = text.index('\n%s%s\n' % (level, marker))
    heads = ['## ', '### '][:len(level) - 2]
    ends = [text.find('\n' + h, start + 1) for h in heads]
    ends = [e for e in ends if e != -1]
    return text[start:min(ends) if ends else len(text)]


class ToolingTest(unittest.TestCase):
    def setUp(self):
        self.text = section('tooling.md', 'Swarm-triggered local deploys')

    def test_no_actions_and_no_tokens(self):
        self.assertIn('No GitHub Actions workflow runs', self.text)
        self.assertIn('no Actions credits', self.text)
        self.assertIn('no AI tokens', self.text)
        self.assertIn('tangentswarm/issues/689', self.text)

    def test_opt_in_config_key(self):
        self.assertIn('`[deploy_on_merge]`', self.text)
        self.assertIn('`config.toml`', self.text)
        self.assertIn('A repository with no entry starts nothing.', self.text)
        for key in ('`unit`', '`scope`', '`branch`', '`remote`', '`deploy_sha`'):
            self.assertIn(key, self.text)

    def test_start_commands(self):
        self.assertIn('systemctl --user start --no-block UNIT', self.text)
        self.assertIn('sudo -n /usr/bin/systemctl start --no-block UNIT', self.text)

    def test_merge_trigger_and_reconcile_pass(self):
        self.assertIn('swarm-webhook gets a merged pull request', self.text)
        self.assertIn('older (`merged_at`)', self.text)
        self.assertIn('A failed start records no success', self.text)
        self.assertIn('`SWARM_REPO_DEPLOY_TRIES` (default 3)', self.text)
        self.assertIn('swarm-promoted runs a reconcile pass', self.text)
        self.assertIn('`git ls-remote`', self.text)
        self.assertIn('One lock serializes', self.text)

    def test_idempotent_host_unit(self):
        unit = section('tooling.md', 'The host unit contract', '### ')
        self.assertIn('The unit must be idempotent.', unit)
        self.assertIn('`.deploy-sha` with `origin/<branch>`', unit)
        self.assertIn('atomic symlink', unit)
        self.assertIn('other than 0', unit)

    def test_config_example_parses_shape(self):
        block = re.search(r'```toml\n(\[deploy_on_merge\]\n.*?)```', self.text, re.S)
        self.assertIsNotNone(block)
        self.assertRegex(block.group(1), r'"OWNER/REPO" = \{ unit = "[^"]+", scope = "user" \}')


class BoardManagerSetupTest(unittest.TestCase):
    def test_section_2_config(self):
        text = section('board-manager-setup.md', '2. The swarm config')
        self.assertIn('**Local deploys on merge, or none.**', text)
        self.assertIn('[deploy_on_merge]', text)
        self.assertIn('Do not add a GitHub Actions deploy workflow.', text)
        self.assertIn(ANCHOR, text)
        self.assertIn('`swarm-repo-deploy config`', text)

    def test_section_6_scripts(self):
        text = section('board-manager-setup.md', '6. Scripts the manager relies on')
        self.assertIn('**The host deploy unit of each repository.**', text)
        self.assertIn('tooling.md#the-host-unit-contract', text)
        self.assertIn('idempotent', text)

    def test_section_7_rules(self):
        text = section('board-manager-setup.md', "7. Rules for the manager bot's prompt or memory")
        self.assertIn('**Deploys are local swarm deploys.**', text)
        self.assertIn('Never add a GitHub Actions deploy workflow', text)
        self.assertIn('`swarm-repo-deploy log`', text)
        self.assertIn(ANCHOR, text)


class AdoptingTest(unittest.TestCase):
    def test_decide_the_deploy_trigger(self):
        text = section('adopting.md', '1. Agree on the basics with the human owner')
        self.assertIn('The deploy trigger.', text)
        self.assertIn(ANCHOR, text)


class ImplishTest(unittest.TestCase):
    def setUp(self):
        self.text = section('team-conventions.md', 'Implish (tangentcode/implish)')

    def test_pull_request_7_is_gone(self):
        self.assertNotIn('pull request #7', self.text)
        self.assertNotIn('only when Michal asks', self.text)

    def test_settled_path(self):
        self.assertIn('A merge to main deploys implish.org production through the local swarm deploy.', self.text)
        self.assertIn('`tangentcode/implish`', self.text)
        self.assertIn(ANCHOR, self.text)

    def test_rules_json(self):
        rules = json.loads(read('rules.json'))['rules']
        rule = next(r for r in rules if r['id'] == 'tc-implish')
        self.assertNotIn('deploy script', rule['text'])
        self.assertIn('local swarm deploy', rule['text'])


class AnchorTest(unittest.TestCase):
    def test_tooling_headings_exist(self):
        text = read('tooling.md')
        self.assertIn('\n## Swarm-triggered local deploys\n', text)
        self.assertIn('\n### The host unit contract\n', text)


if __name__ == '__main__':
    unittest.main()
