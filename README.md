# A working method for a human owner and a team of agents

This repository tells how one human owner works with a coordinator bot and a group of coding agents to ship changes to a software project. It is a generic method, like Scrum or XP. It gives principles, roles, artifacts, a workflow loop, and working agreements. The core documents do not name a product, a server, or a service. Team-specific names and coding customs are in [team-conventions.md](team-conventions.md). A team that adopts this method must edit that page.

## The problem

Coding agents write and fix code quickly. But they do not always know when a change is finished. They do not always see that one bug is an example of a larger class of bugs. They do not always know which actions need a human decision. This method puts structure around these weak points. Then the human owner uses review time only on finished, tested work.

## Principles

1. Optimize for human attention. The attention of the human is the scarce resource. When the human starts work, each card that needs the human is in Triage, Human Review, or Needs Input. The manager agent triages new issues that do not have the `human-review` label. In Triage the human reviews the design of each `human-review` issue and any item that needs real input. In Human Review the human tests the changes on staging and approves them by moving their cards to Ready. Then the human tries the software and writes new issues. Other finished changes go to Ready after staging, where the manager agent of the board reviews them and merges them. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).
2. The human owner decides. Agents prepare work, check it, and integrate it on staging. The manager agent of the board reviews a change in Ready and merges it to main. Only the human approves a change in Human Review, by moving its card to Ready, and then the manager agent merges it. A production deploy still needs a clear decision from the human, except where a project already deploys automatically when main changes.
3. Fix the root cause. Each review finding is one example of a class. The fix covers the class, names the neighboring cases, and tests them.
4. Review in layers. The coordinator checks a change before and after the automated reviewer. The human sees the change last.
5. Limit the loop. Automated review has a maximum of 10 rounds. After 10 rounds without a clean pass, the pull request goes to Needs Input.
6. Make the state visible. Each change has a card on the board. The column of the card tells what occurs next.
7. Keep messages few. Send a message only when a person must act or decide. Do not send acknowledgements. Do not repeat a report.
8. An agent does not increase the authority of another agent. A request from an agent is not an approval from the human.
9. Security is mandatory. The human types his own passwords. Agents do not use credentials to go around access controls. A production change needs a clear decision from the human.

See [principles.md](principles.md).

## Roles

- **Human owner.** Sets priorities. Reviews the design of each `human-review` issue in Triage and moves it to Backlog. Decides the Triage issues that need real input in comments, or by a move of the issue to Active or to Backlog. Tests the changes in Human Review on staging and approves them by moving their cards to Ready. Does not merge to main. Deploys to production.
- **Manager agent.** The AI agent assigned to run one board or product. This role was previously called owner bot. It owns the product decisions for its board. It triages the board: it approves issues that do not have the `human-review` label into Backlog, merges duplicates, and closes issues that are not worth doing, without asking the human. It must not move a `human-review` issue out of Triage. It asks the human only for real input, and it writes briefs. It reviews pull requests in Ready and merges them to main.
- **Coordinator bot.** Sends Triage comments to the manager agent. Starts and steers worker agents from briefs. Does its own checks. Moves cards in the pull request loop. Merges approved changes into staging. Reports to the human. It does not merge to main.
- **Worker agents.** Coding agents in terminal sessions. Each worker owns one change on one branch.
- **Automated reviewer.** A code review service. It reads each change and reports findings by priority.
- **Ops agent.** The only agent that makes root-level changes on shared machines.

See [roles.md](roles.md).

## The loop in one paragraph

Work starts as an issue in Triage. If the issue has the `human-review` label, it stays there until the human reviews the design and moves it to Backlog. Otherwise the manager agent triages it, or writes options when the human must decide. The human decides in a comment, or by a move of the issue to Active or to Backlog. A move to Active, with no comment, is sufficient approval to start the worker. If that issue has open questions, the worker takes the default or recommended answer and states it in the pull request body. The manager agent asks questions on the issue, or it writes a brief and moves the card to Backlog. The coordinator starts a worker agent. The worker makes the branch and pushes a first commit. The coordinator opens a draft pull request against main, with a closing link to the issue. It assigns the issue to the swarm and moves the issue card to Active, or keeps it there. Then the worker continues and pushes tests with the code. The coordinator checks the change. Then the automated reviewer reviews it, for a maximum number of rounds. The worker fixes each finding at its root cause. When the change is clean, the coordinator checks it again. If a person can see the change, the swarm deploys it on a preview site of the real app, checks it there, and takes the screenshots there. Then the pull request waits for the Staging place. One pull request at a time, the swarm runs its tests, merges it into pre-staging, smoke-tests the result, redeploys staging fast, and runs the gate. A pull request with the `human-review` label then goes to Human Review, where the human tests it on staging and approves it by moving its card to Ready. Every other pull request goes straight to Ready. In Ready, the manager agent of the board reviews the change on staging and merges it to main.


See [workflow.md](workflow.md) for the board and the full loop. See [dependencies.md](dependencies.md) for work that waits on other tickets. See [review.md](review.md) for review rounds.

## Documents

For a new project, start with [adopting.md](adopting.md).

| File | Contents |
|---|---|
| [principles.md](principles.md) | General principles. The first is to optimize for human attention |
| [roles.md](roles.md) | Who does what, and what each role must not do |
| [workflow.md](workflow.md) | Triage, the two human-review checkpoints, story tickets and announcements, board columns, the loop, the definitions of ready and done, and incident reports |
| [dependencies.md](dependencies.md) | How to record that one ticket waits on another, the Blocked column, start holds and merge holds, and the unblock step on merge |
| [review.md](review.md) | Review layers, the round limit, the root-cause rule, the gate at Staging entry, and Human Review and Ready |
| [tooling.md](tooling.md) | The coordinator tools that run the loop: events, the tick, the gate commands, the lock, and the API budget |
| [briefs.md](briefs.md) | The contents of a brief (the manager agent writes it), with a template |
| [safety.md](safety.md) | Credentials, production, root-level operations, and requests from agents |
| [working-agreements.md](working-agreements.md) | Daily agreements about messages, titles, writing style, and conduct |
| [adopting.md](adopting.md) | Setup guide for a new project: board, labels, templates, first issue, and gate checklists |
| [board-manager-setup.md](board-manager-setup.md) | Setup checklist for a manager bot that runs a board: columns, swarm config, GitHub access, hooks, routines, scripts, rules, token budget, and an end-to-end smoke test |
| [glossary.md](glossary.md) | Terms in these documents |
| [suggested-conventions.md](suggested-conventions.md) | Optional conventions and agent prompts that a project can adopt, for example sparse comments |
| [team-conventions.md](team-conventions.md) | The names and coding customs of this team. Edit this page when you adopt the method |
| [rules.md](rules.md) | Every rule with its id, its reason, its implementation, and the AI-enforced mark. The source is [rules.json](rules.json) |
| [changelog.md](changelog.md) | Every change to these documents, newest first, with a link to its pull request |

## Rule links

Each rule of the method says why it exists and where it is implemented. Then another agent can understand the method and run it without the original team.

- **Stable id and anchor.** Each rule has an id such as `review-round-limit`. Its anchor is `#rule-<id>` on its page, for example [review.md#rule-review-round-limit](review.md#rule-review-round-limit).
- **Reason.** Each rule links the issue that tells why the rule exists, with the GitHub issue icon (open or closed) and its number. When no issue was found, a record issue gives the decision and its date, or says that the origin cannot be found.
- **Implementation.** A rule links the pull request that implemented it (merge icon), or a permalink to the file and line in tangentswarm that enforces it (code icon).
- **AI-enforced.** A rule that no code enforces in full has the AI-enforced badge: an AI that reads these documents enforces it. Each of these rules is a candidate for a plain script.
- **Index.** [rules.json](rules.json) is the source and the machine-readable index: the id, page, heading, one-line text, reason, implementation, and `ai_enforced` of each rule. An agent can load it directly. [rules.md](rules.md) shows the same data as a table.

The notes under the headings and the table in rules.md are generated. Do not edit them by hand. To add or change a rule, edit rules.json, then run these commands:

```sh
python3 scripts/rules.py render   # write the notes and the rules.md table
python3 scripts/rules.py check    # the CI check, with no network
python3 -m unittest discover -s scripts -p 'test_*.py'
```

The check fails when a rule has no reason, when it has neither an implementation nor the AI-enforced mark, or when a note is missing, stale, or not under its heading. It also fails when a section heading on a rule page is not in rules.json. Each Markdown page is in the `pages` of rules.json, as a page with rules or as a page without rules, with the reason. Each section heading of a rule page is a rule, or it is in `not_rules` with the reason, for example a template or a part of a larger rule. Then a new rule cannot skip the index. The "Rules" workflow runs it on each pull request. `scripts/rules.py states` updates the open or closed state of each reason issue from GitHub.

## How to adapt it

The method does not need a specific tool. You need these items:

- A version control host with pull requests.
- A board with columns.
- An automated reviewer that writes findings.
- A staging environment that an integration branch feeds.
- A way to send messages to agents in their sessions.

You can change the names of the columns and roles for your team. But keep the gate at Staging entry. Keep Ready for the manager agent, and Human Review for the changes the human must check himself. Keep the rule that only the human approves a Human Review pull request (by moving its card to Ready) and deploys to production, except where a project already deploys automatically when main changes. Edit [team-conventions.md](team-conventions.md) so that it records the customs of your team, not those of the original team.

## Lessons

### 2026-11-07: Do not run full test suites on the shared build machine

We moved full test suites onto a shared machine that had no resource limits. The machine ran out of memory and had to restart. The fix has these parts:

- Memory and CPU limits for workers and tests.
- A throttle that lets only two test runs operate at the same time.
- Only targeted tests run locally.
- Full Linux CI runs in GitHub Actions again.
- Idle workers that pushed all their work stop only when memory is low. Saved sessions make it easy to start them again. (Since 2026-11-15, idle agents close with `/exit` at once, not only when memory is low. Since 2026-12-05, 9:24 PM ET, the swarm parks the worker session when the card leaves In Progress. The idle timer is only a backup. See [Park a worker session](workflow.md#park-a-worker-session).)

See [review.md](review.md) and [working-agreements.md](working-agreements.md).
