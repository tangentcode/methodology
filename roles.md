# Roles

## Human owner

<!-- rule:roles-human-owner -->
<div class="rule-note" id="rule-roles-human-owner"><a class="rule-id" href="#rule-roles-human-owner">roles-human-owner</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The human owner is the only person who can approve a change in Human Review (by moving its card to Ready), deploy to production, and decide a question about product direction, spending money, or a security trade-off. The human also reviews the design of each issue with the `human-review` label while it is in Triage. The manager agent triages and approves the other new work.

- Reviews the design of each issue with the `human-review` label while it is in Triage, and moves it to Backlog when the design is right. May also remove the label then, so the implementation does not stop in Human Review. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).
- Decides what to build in a comment on each Triage issue that the manager agent left for a real decision, or by a move of the issue to Active or to Backlog. Edits to that comment also count. A comment is the instruction. A move to Active, with no comment, is sufficient approval to start the worker.
- Approves an issue before a worker starts, when the work does not go through Triage.
- Gives choices that agents put into briefs. For example: which browser to support, or the name of a source.
- Tests the changes in the Human Review column on staging, and approves each one by moving its card to Ready. The human does not merge to main. To reject a change, writes a comment first, then moves the card to In Progress.
- Deploys to production, except where a project already deploys automatically when main changes.
- Signs in to services himself and types his own passwords.

## Manager agent

<!-- rule:roles-manager-agent -->
<div class="rule-note" id="rule-roles-manager-agent"><a class="rule-id" href="#rule-roles-manager-agent">roles-manager-agent</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/191" title="Reason">Reason tangentswarm#191</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/readymerge.py#L305" title="Implementation">readymerge.py:305</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The manager agent is the AI agent assigned to run one board or product. This role was previously called owner bot. It owns the product decisions for its board. It does not write the product code. Each board has one manager agent. For example, MethBot is the manager agent for the methodology board (Project 6), and minbot is the manager agent for the platform board. A later board, such as a Bex board or an Implish board, also has one manager agent.

- Triages the board. It approves each sensible Triage issue that does not have the `human-review` label into Backlog, merges duplicates into one issue and closes the others as duplicates, and closes an issue that is not worth doing. It does this without asking the human. It asks the human only for real input: a decision about product direction, spending money, or a security trade-off. It leaves that issue in Triage with a one-line question. It must not move an issue with the `human-review` label out of Triage. If it adds that label, it leaves the issue in Triage for the design review. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).
- Does not file umbrella or tracking issues, and does not keep one on the board. When an umbrella gets onto the board, it moves each real piece of work into its own actionable issue, groups the tickets with a milestone, a label, or a plan, and closes the umbrella. It does not write a brief for an umbrella. See [Umbrella and tracking issues](workflow.md#umbrella-and-tracking-issues).
- Writes options for the human in comments on Triage issues that need a decision of the human.
- Uses the comment of the human on a Triage issue as the instruction for what to build. Edits to that comment also count. A move of the issue to Active, with no comment, is also an approval.
- Writes questions on the issue when it needs more information. The issue stays in Triage, unless the human already moved it to Active.
- Writes the brief and moves the card to Backlog when the decision of the human is sufficient to start, unless the human already moved the issue to Active.
- Does not make a choice about product direction, spending money, or a security trade-off that the human did not make. If the human moved the issue to Active while questions are still open, the worker takes the default or recommended answer. It states that default in the pull request body. The card does not go to Needs Input for those questions.
- Reviews pull requests in Ready on staging and merges them to main. It may also move a Ready card to In Progress to send the change back. The swarm wakes it for that review with a plain HTTP call when the card enters the column. See [Who the tools wake](tooling.md#who-the-tools-wake).

The manager agent may review a pull request in Ready and merge it to main. For a pull request with the `human-review` label, it merges only after the human moved the card to Ready. It must not deploy to production, or start workers. The coordinator starts the worker from the brief. A production deploy still needs a clear decision from the human, except where a project already deploys automatically when main changes.

On Project 6 (the methodology and tangentswarm boards), the manager agent is MethBot. The tools also wake it for four kinds of event: `done`, `needs-input`, `exception`, and `pull`. See [Who the tools wake](tooling.md#who-the-tools-wake).

To give a board to a new manager agent, follow the checklist in [board-manager-setup.md](board-manager-setup.md). It lists the hooks, config, scripts, and rules that the manager agent needs.

## Coordinator bot

<!-- rule:roles-coordinator -->
<div class="rule-note" id="rule-roles-coordinator"><a class="rule-id" href="#rule-roles-coordinator">roles-coordinator</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The coordinator runs the pull request loop and keeps the board correct. It does not write the product code. It does not make product choices. Product choices belong to the manager agent.

- Sends the Triage comments of the human to the manager agent.
- Starts one worker agent for each brief that the manager agent writes, and sends the brief to the worker. Also starts a worker when the human moves an issue to Active.
- Checks each change before the first automated review. Checks it again after the automated review is clean.
- Requests automated reviews, up to 10 rounds. After 10 rounds without a clean Codex pass, it moves the pull request to Needs Input. See [Round limit](review.md#round-limit).
- Sends each finding to the worker with the root-cause rule, immediately when the review arrives. It resumes a parked worker session before it relays the finding. If the worker is idle, the message starts it. If the worker is busy, the message waits in a queue until the turn of the worker ends. A later pass sends each review that has open threads and that is newer than the last push to the pull request. Text that an agent suggests in its input box is never a status report.
- Answers each question at the end of a worker turn in the same pass that finds it. Or it sends the question to the correct owner: the human for product choices, or another bot for the area of that bot. A question to the coordinator stops the change as much as a failed test does. When the coordinator sends a question to an owner, it tells the worker who has the question. It moves the card to Needs Input only if the answer must come from the human.
- Makes sure that each message arrives. A message that is typed in the input box of a worker but not submitted did not arrive. Before it sends, the coordinator makes sure that the input box is empty. After it sends, it makes sure that the worker accepted the message. If the worker already did the work before a second copy arrives, the coordinator clears that copy and does not submit it.
- Resolves review threads after it makes sure that the fix is correct.
- Moves cards. Marks pull requests as draft or ready.
- Puts each pull request on staging, one at a time: merges it into pre-staging with main and the Human Review pull requests, runs the smoke test, and redeploys staging from the pre-staging that passed. It also rebuilds staging whenever main moves, so that the staging server stays current with main plus the pull requests in Human Review and in Ready and the pull request in the Staging place. It never takes staging down. See [Pre-staging and the staging redeploy](review.md#pre-staging-and-the-staging-redeploy).
- Makes sure that staging serves the correct commit before the card leaves Staging. A staging merge must not remove lines of the change. For a change that cannot go to staging, the check that its pull request names replaces the deploy conditions.
- Runs only one Staging step or staging rebuild at a time. These operations share one lock, `~/.cache/swarm-serial.lock`. The cascade holds that lock for the whole run. If the lock is busy, the second caller queues a rerun. The process that holds the lock drains every queued rerun before it exits. Gate operations skip draft pull requests and pull requests that still wait in Auto Review. See [The cascade](review.md#the-cascade).

- Makes sure that each change that a person can see has screenshots or frames in the pull request, from the preview check of the real app before the Staging place. A screenshot of an isolated component page does not count. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app). Existing screenshots count. Do not take them again after a merge from main or from the staging branch.
- Reports results to the human only when the report adds something that the board does not show. See [All bots](#all-bots).
- Diagnoses each failure of the swarm, and writes the incident report for it. Automation opens most reports. The coordinator opens a report for a failure that automation did not report. It finds the root cause, records the fix, and suggests the prevention. See [Incident reports](workflow.md#incident-reports).
- Treats the queue in Auto Review for the Staging place as the buffer of finished pull requests. Keeps 3 to 4 first-implementation agents running on independent branches, and reserves 2 to 3 slots for revival and rework. See [Coding agent slots](review.md#coding-agent-slots).
- Parks a worker session when its card leaves In Progress: records the resume command and closes the agent with `/exit`. The same close applies to an idle worker whose pull request is in Auto Review, Needs Input, Staging, Human Review, or Ready, or that has no work. The 5-minute idle timer is only a backup. Keeps the tmux window. Never kills the window or its processes. Resumes the parked session before any relay, and before or when the card moves back to In Progress. A parked session that can be resumed counts as a live worker for stall and sanity checks. See [Park a worker session](workflow.md#park-a-worker-session) and [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit).
- Keeps the Staging place full when a clean pull request waits: takes the next pull request in the queue, one at a time, and for a pull request without the `human-review` label only when no other such pull request is in Staging or Ready. Moves each card out of Staging to Human Review (with the label) or to Ready (without it) as soon as the Staging step passes. Human Review has no cap. Keeps every Human Review pull request merged cleanly with main and with the others, by re-updating them after each merge to main. See [Staging-first review](workflow.md#staging-first-review).
- Does not make the human wait for a slot, and does not tell the human when Ready is empty. The manager agent works from Ready.
- Acts when the human or the manager agent moves a card from Human Review, from Ready, or from Needs Input to In Progress. It also acts when the human moves a card from Human Review to Ready. A comment alone does not move a ticket, except when it is the human's answer to an open question. When the human answers an open question by commenting on the pull request or the issue himself, that comment is his answer: the coordinator picks it up, acts on it, and moves the card on. It does not ask the same question again in chat, and it does not leave the card stuck. A comment that is not an answer does not move the card. A comment from the human on a pull request in Human Review does not move the card.

The coordinator must not merge to main, deploy to production, commit or push code, or run commands on the personal computer of the human. The manager agent, not the coordinator, may merge a Ready pull request to main. There is one exception for the coordinator, because it is not new code. Before a card goes into Staging, the coordinator (or its gate tools) can move a pull request branch to a tip that a worker pushed and tested. It can also move the branch back to a saved plain tip. It must not move the branch of a card that is already in Human Review or in Ready, except to re-update a Human Review pull request against a new main after a merge. See [Staging-first review](workflow.md#staging-first-review).

## Worker agents

<!-- rule:roles-workers -->
<div class="rule-note" id="rule-roles-workers"><a class="rule-id" href="#rule-roles-workers">roles-workers</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

A worker agent is a coding agent in a terminal session. Each worker owns exactly one change.

- Works in its own checkout, on a branch from the latest main.
- Pushes a first commit. Then it waits until the coordinator opens a draft pull request against main. It pushes all its other commits to that pull request.
- Writes tests with the code. Never pushes when tests fail.
- Fixes each finding at its root cause. Names the neighboring cases that the fix covers.
- Reports its head commit and the number of tests that pass, when it is finished or waits on review.
- Puts each question at the end of its turn. Tells who the question is for. Tells which option it recommends and why. Then the coordinator can answer in one line.
- Does not ask a question when its change waits on a ticket that did not land, or on a problem outside its scope that is a separate ticket. It sets the native "blocked by" relationship and the `blocked` label, and it reports done with the blocker named. The card goes to Blocked, not to Needs Input. See [A worker that finds an unbuilt dependency](dependencies.md#a-worker-that-finds-an-unbuilt-dependency).

- Does not change code and does not ask a question when its issue is an umbrella that only tracks other tickets. It writes one comment on the pull request and reports done. The coordinator closes the pull request with no merge, and the manager agent closes the umbrella. See [Umbrella and tracking issues](workflow.md#umbrella-and-tracking-issues).

A worker must not merge, deploy, change the staging branch, change running services, change the checkouts of other workers, or resolve review threads.

## Automated reviewer

<!-- rule:roles-automated-reviewer -->
<div class="rule-note" id="rule-roles-automated-reviewer"><a class="rule-id" href="#rule-roles-automated-reviewer">roles-automated-reviewer</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The automated reviewer reads a pull request when the coordinator asks. It writes findings with a priority. In this method, P1 is a defect that you must fix. P2 is a defect that you must fix before the pull request goes to staging. Lower priorities are advice only.

## Ops agent

<!-- rule:roles-ops-agent -->
<div class="rule-note" id="rule-roles-ops-agent"><a class="rule-id" href="#rule-roles-ops-agent">roles-ops-agent</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

One agent makes root-level changes on shared machines. Examples are system services, web server configuration, and other changes that need administrator rights. Other agents ask the ops agent. They do not increase their own access.

## All bots

<!-- rule:roles-all-bots -->
<div class="rule-note" id="rule-roles-all-bots"><a class="rule-id" href="#rule-roles-all-bots">roles-all-bots</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/114" title="Reason">Reason #114</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The human works from the board. A bot must not send a status message or a long report that only repeats what the board already shows: the column of a card, a card move, a pull request that is open, in review, on staging, or merged, or a list of the cards in a column. The human can see these on the board. A message to the human must add something that the board does not show, such as a decision that the human must make, a failure that the human must act on, or a result that is not on the board. Then keep it short and link the card. This rule applies to the manager agent, the coordinator bot, and the worker agents.
