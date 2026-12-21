# Team conventions

These are the conventions of our team. A team that adopts this method must edit this page for its own conventions.

## Title prefixes

<!-- rule:tc-title-prefixes -->
<div class="rule-note" id="rule-tc-title-prefixes"><a class="rule-id" href="#rule-tc-title-prefixes">tc-title-prefixes</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/323" title="Reason">Reason #323</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The general rules for issue and pull request titles are in [working-agreements.md](working-agreements.md#issue-and-pull-request-titles).

Our team also uses short product prefixes in titles. We do not write the full product names:

| Prefix | Product |
|---|---|
| `avo:` | Minavo |
| `mn:` | Minneron |
| `mn/avo:` | Minneron and Minavo together |
| `ptw:` | Pawn Takes World |
| `swarm:` | Swarm tooling |
| `ci:` | Continuous integration |

Put the prefix at the start of the title when the work is about that product. Use `mn/avo:` when the work is about the two products. Example: a search box that should filter Recent items in Minavo and Minneron has the title `mn/avo: a search box should filter Recent items`.

## Announcements

<!-- rule:tc-announcements -->
<div class="rule-note" id="rule-tc-announcements"><a class="rule-id" href="#rule-tc-announcements">tc-announcements</a> <a class="rule-reason octicon-issue-opened" href="https://github.com/tangentcode/methodology/issues/79" title="Reason">Reason #79</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The general rule is in [Story tickets and headline-driven design](workflow.md#story-tickets-and-headline-driven-design). Our team uses these names:

- Announcements live in Minneron. Their own GitHub repository backs them. They are not issues on a board.
- Minneron publishes the announcements as pages on a website: the feed or blog of what is new. That website and its publishing path are not built yet. A separate ticket tracks them.
- A post on X or on the blog goes out through the usual draft-and-confirm path. The human confirms each post.

## Window names

<!-- rule:tc-window-names -->
<div class="rule-note" id="rule-tc-window-names"><a class="rule-id" href="#rule-tc-window-names">tc-window-names</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/117" title="Reason">Reason #117</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Give each tmux window of a worker the name `<code>-<PR>-<branch>`.

- `code` is a short code for the git repository, not for the product. Each window for the platform repository uses `mn`. The methodology repository uses `meth`. The swarm tooling repository uses `swarm`. Each other repository has its own short code.
- `PR` is the pull request number, not the issue number. Do not add zeros before the number. For a speculative branch with the name `<branch>-vN`, use the pull request number of the base branch.
- `branch` is the branch name, with each `/` changed to `-`.
- Keep the windows of a session sorted by name. Then the codes stay in groups, and the pull request numbers in a group stay in numeric sequence.
- Example: the platform window for pull request 372 on branch `mn-view-renders` has the name `mn-372-mn-view-renders`.

## Speculative branch names

<!-- rule:tc-branch-names -->
<div class="rule-note" id="rule-tc-branch-names"><a class="rule-id" href="#rule-tc-branch-names">tc-branch-names</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/323" title="Reason">Reason #323</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

When a worker rebases a change onto a stack, the speculative branch has the name `<branch>-vN`. `v0` is the plain original branch. The next try is `-v1`, then `-v2`, and so on. The rules for when to make and install these branches are in [workflow.md](workflow.md#just-in-time-review).

## Comments

<!-- rule:tc-comments -->
<div class="rule-note" id="rule-tc-comments"><a class="rule-id" href="#rule-tc-comments">tc-comments</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/34" title="Reason">Reason #34</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Our team uses the sparse-comments convention in [suggested-conventions.md](suggested-conventions.md#sparse-comments-and-a-file-summary). Each file starts with a summary of one or two lines.

## Incident reports

<!-- rule:tc-incident-reports -->
<div class="rule-note" id="rule-tc-incident-reports"><a class="rule-id" href="#rule-tc-incident-reports">tc-incident-reports</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/81" title="Reason">Reason #81</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/alerts.py#L220" title="Implementation">alerts.py:220</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The general rule is in [workflow.md](workflow.md#incident-reports). Our team uses these names:

- Reports are issues in `tangentcode/methodology`, on the methodology board (Project 6). Use the template in `.github/ISSUE_TEMPLATE/incident.md`.
- swarmbot diagnoses each failure.
- The pane watcher and the watchdog (`swarm-watch`, tangentswarm #40) open reports automatically. The hourly sanity check (tangentswarm #43) will also open one report for each finding.
- Examples of the shape: methodology #82, #83, #84, and #87.

## Platform self-review and Codex guidelines

<!-- rule:tc-platform-self-review -->
<div class="rule-note" id="rule-tc-platform-self-review"><a class="rule-id" href="#rule-tc-platform-self-review">tc-platform-self-review</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/241" title="Reason">Reason #241</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule records [methodology #241](https://github.com/tangentcode/methodology/issues/241). See classes 6, 7, and 8 in [Recurring finding classes](review.md#recurring-finding-classes).

- **AGENTS.md.** The self-review rule and the "Review guidelines" section of the platform AGENTS.md contain these three lines, word for word. Then Codex checks them in round 1.
  - "Any code that replaces or deletes user data: make it fail at each step (read old, back up, write new) and prove nothing is lost. Add a test that injects each failure."
  - "After every `await`, re-resolve row indices, the active document, and the undo stack you captured before it. Add a test that edits or switches tabs while the await is pending."
  - "Mode or session state you set (scripted dictation, transcript maps) must be cleared on every exit path, including errors."
- **Briefs.** A brief for a platform change that touches `AttachClipCmd`, `LineAudio`, `PiperPlugin`, `VideoStreams`, replay code (for example `replay.rs`), or dictation code repeats these three lines in its self-review checklist. It also lists the three tests in [Tests for code that replaces user data or awaits](review.md#tests-for-code-that-replaces-user-data-or-awaits).

## Implish (tangentcode/implish)

<!-- rule:tc-implish -->
<div class="rule-note" id="rule-tc-implish"><a class="rule-id" href="#rule-tc-implish">tc-implish</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/325" title="Reason">Reason #325</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

These are the local conventions of the implish repository. Its board is org Project 5. The coordinator and the manager agent of that board is ImplishBot. The human owner is Michal.

- **No staging yet.** Implish is a static site with no backend, and it has no staging site. Skip the Staging steps until there is one. Say so in each pull request. The Staging column stays on the board, and it stays empty. A pull request that passed its Codex rounds and its post-check waits in Human Review. Michal approves it by moving its card to Ready.
- **ImplishBot merges from Ready.** ImplishBot is the manager agent for implish. It merges a pull request to main only after Michal moved its card to Ready. Michal never presses merge. A worker never merges.
- **The `approved` label is retired.** A move of an issue from Triage to Backlog is the approval. The `parked` label is retired. The Blocked column, formerly named Parked, holds cards that wait on other tickets. See [dependencies.md](dependencies.md).
- **Only one deploy path.** A merge to main deploys implish.org production through the local swarm deploy. The `[deploy_on_merge]` entry for `tangentcode/implish` names the systemd unit on the coordinator host. See [Swarm-triggered local deploys](tooling.md#swarm-triggered-local-deploys). Michal decided this on 2026-12-18 ([methodology #408](https://github.com/tangentcode/methodology/issues/408)). Implish has no GitHub Actions deploy workflow. Nobody deploys by hand, and no worker deploys.
- **b4 is read-only.** The b4 checkout (`~/ver/b4`) is read-only for implish work. Implish code that must run on b4 goes in the implish repository.
- **Labels.** The board uses `fast-track`, `slow-track`, `human-review`, `blocked`, `ui`, `needs-decision`, and `follow-up`. A pull request copies the labels and the milestone of its issue.
- **Cards.** Every open issue and every open pull request has a card on Project 5. An issue with one open linked pull request in a flow column is in Active.
- **Window names.** The repository code is `imp`. Example: `imp-22-rtl-eval`.
- **Node.** On the build machine, use `/usr/bin/node` (v21). The default `node` there is too old for the build.
