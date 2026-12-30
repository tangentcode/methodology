# Workflow

## Artifacts

- **Issue.** Gives one goal, the approach, and the acceptance criteria. Work starts as an issue in Triage. The manager agent triages issues that do not have the `human-review` label. An issue with that label stays in Triage until the human reviews the design and moves it to Backlog. The human also decides what to build in a comment on a Triage issue, or by a move of the issue to Active or to Backlog. A feature request title says what the thing should do, and uses "should". A plain present-tense title is a bug report. Each issue has a type: Feature, Bug, or Task. See [working-agreements.md](working-agreements.md). When that is possible, the issue includes a mockup of how the change should look or work. See [Triage](#triage).
- **Brief.** The instructions of the manager agent to one worker for one change. A change is a full issue or a named part of one. See [briefs.md](briefs.md).
- **Pull request.** One for each change of a worker. Its branch starts from main, and it targets main. It starts as a draft. An issue usually becomes one pull request. But you can divide a large issue into many pull requests. Each one has its own worker and branch, and each one names the part of the issue that it covers. Only one of those pull requests is in a flow column at a time. If a follow-up must run at the same time as the first change, for example to supply evidence, make the follow-up a separate issue. A partial pull request refers to the issue without a closing keyword, for example `Part of #N`. Only the pull request that completes the acceptance criteria of the issue uses a closing keyword, such as `Fixes #N`. Thus a merge of a partial change does not close the issue too early. A Dependabot pull request needs no closing link. The author decides (`dependabot[bot]`). Every other step is the normal flow. The title completes the sentence "Merging this pull request will ..." and starts with a verb in the imperative.
- **Announcement.** The customer-facing text and picture of one story ticket. The author of the issue writes it before the work starts, and it is published when the change reaches production. See [Story tickets and headline-driven design](#story-tickets-and-headline-driven-design).
- **Board.** One card for each issue or pull request. The column tells what occurs next.
- **Staging branch.** An integration branch that collects changes for tests on the staging environment. It is never merged into main.
- **Pre-staging.** A separate checkout of the staging branch, on its own port on the build host. The swarm builds and smoke-tests the next staging there. Only a pre-staging that passed is deployed to the staging environment. See [Pre-staging and the staging redeploy](review.md#pre-staging-and-the-staging-redeploy).
- **Incident report.** An issue on the board of the methodology that records one failure of the swarm: what happened, why, the fix, and the prevention. See [Incident reports](#incident-reports).

## Milestones and labels

<!-- rule:workflow-labels-milestones -->
<div class="rule-note" id="rule-workflow-labels-milestones"><a class="rule-id" href="#rule-workflow-labels-milestones">workflow-labels-milestones</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/68" title="Reason">Reason #68</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/labels.py#L115" title="Implementation">labels.py:115</a></div>
<!-- /rule -->

A pull request inherits the labels and the milestone of every issue that it fixes. Then a board filter can show the issues and the pull requests together, and the maintainer can find the pull request on the board.

This rule is from 2026-11-14, 7:21 PM ET, with a label decision at 7:22-7:23 PM ET.

- When you open a pull request for an issue, copy the milestone and the labels of that issue onto the pull request.
- When an issue gets a milestone or a label, or those change, while a pull request for it is open, copy the new milestone and labels onto the pull request.
- If one pull request fixes issues with different milestones, use the milestone with the earliest deadline.
- If one pull request fixes more than one issue, it receives every inherited label from each of those issues. One pull request can fix more than one Active issue only as [One pull request for several issues](#one-pull-request-for-several-issues) says. Then all of those issues are in Active while the pull request is open, except an issue with the `work2` label, which stays in Inbox.
- The swarm tools copy the labels and the milestone when the pull request opens, and again when the issue or the pull request is edited. A sweep backfills existing pull requests that are missing them.

The maintainer expects the `fast-track` label, the `human-review` label, and the `story` label. The `story` label marks a user-facing ticket that gets an announcement. See [Story tickets and headline-driven design](#story-tickets-and-headline-driven-design). The `human-review` label marks two human checkpoints: design in Triage, and implementation in Human Review. See [The human-review label: two checkpoints](#the-human-review-label-two-checkpoints). The tools copy it from the issue onto the pull request, like `fast-track`. Most tickets do not have it. Those go through staging straight to Ready. The `MinBot-passed` and `swarm` labels are retired. Bots must not invent labels. They may copy an inherited label, such as `fast-track` or `human-review`, from an issue onto its pull request. They must not add `MinBot-passed` or `swarm`. Swarm assignment comes from the Project 4 card or the assignee, not from a label. A state is a column, not a label: there is no `run-ci` label, because whether a pull request is in its test run is shown by the Staging column. The gate checks a MinBot pass comment on the exact head, not a `MinBot-passed` label. The `merge-ready` and `pre-merging` labels are retired with the pre-merging of Ready pull requests (see [Staging-first review](#staging-first-review)). See [The gate at Staging entry](review.md#the-gate-at-staging-entry).

The `slow-track` label is the opposite of `fast-track`. It keeps low-priority work in reserve, so the swarm does not spend the maintainer's tokens on it during the week. An example is a port of working code to another language, with no new features. The tools copy it from the issue onto the pull request, like `fast-track`.

- When the swarm picks the next Backlog ticket on any board, it skips a ticket with the `slow-track` label while slow-track pickup is off. The ticket stays in Backlog.
- Slow-track pickup turns on by itself in the last day before the maintainer's token allowance refreshes. Different services refresh on different days. For now the swarm uses one weekly reset, Friday at 23:00 America/New_York, so the window is Thursday 23:00 to Friday 23:00. The reset day and time are one value in the swarm config.
- The maintainer can turn pickup on ("burn them") or off at any time. He tells the manager agent, and it sets the manual override. The override stays until it is set back to automatic.
- While pickup is on, slow-track tickets come after every other Backlog ticket in the pick order.
- The label only affects the start of new work. A slow-track pull request that is already in flight keeps its place in every queue.

### The Agent field and the cloud label

<!-- rule:workflow-agent-cloud -->
<div class="rule-note" id="rule-workflow-agent-cloud"><a class="rule-id" href="#rule-workflow-agent-cloud">workflow-agent-cloud</a> <a class="rule-reason octicon-issue-opened" href="https://github.com/tangentcode/methodology/issues/455" title="Reason">Reason #455</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule is from the maintainer, 2026-12-30 ([methodology #455](https://github.com/tangentcode/methodology/issues/455)). Some tickets are worked by an agent other than Claude, and some by a worker in a vendor's cloud instead of a worker on tcode. The first such ticket is [tangentproofs/laptop #88](https://github.com/tangentproofs/laptop/issues/88), which goes to Codex cloud.

**The Agent field.** Each board has a single-select field named Agent on its GitHub Project. Its values are the model families `claude`, `codex`, and `gemini`. The field says which agent works the card.

- An empty Agent field means the default agent of the board. Today that default is Claude, in a local tmux worker on tcode.
- The values name model families, not products. There is no separate `jules` value: Jules is the cloud runner of the gemini family (see the table below).
- Only the maintainer, or a bot that he told, sets the Agent field. The swarm reads it. It does not change it, except to copy it (see below).

**The `cloud` label.** The `cloud` label says where the worker runs. A card with the `cloud` label runs in the cloud of its agent's vendor, not in a local tmux worker on tcode. A card with no `cloud` label runs locally, as it does now.

| Agent | No `cloud` label | With the `cloud` label |
|---|---|---|
| empty (the board default) or `claude` | Local Claude CLI in a tmux window on tcode | Claude cloud (`claude --cloud`) |
| `codex` | Local Codex CLI in a tmux window on tcode | Codex cloud (`codex exec --cloud`) |
| `gemini` | Local Gemini CLI in a tmux window on tcode | Jules, Google's cloud agent (`jules remote new`, or the Jules API) |

**What reads them.**

- The Backlog pull and the launch read the Agent field and the `cloud` label of the issue, and they pick the worker from the table above.
- Until the launch of cloud and non-Claude workers exists, local pickup skips a card with the `cloud` label, or with an Agent value other than empty or `claude`. The card stays in Backlog, and no local Claude worker starts on it. See [tangentswarm #1029](https://github.com/tangentcode/tangentswarm/issues/1029) and [tangentswarm #1030](https://github.com/tangentcode/tangentswarm/issues/1030).
- A local worker for codex or gemini (no `cloud` label) starts only when the swarm knows how to run that CLI in tmux. Until then, the card stays in Backlog, and the coordinator posts one comment that says so. It does not go to Needs Input, because that column is only for a real question for the maintainer.
- A cloud worker takes no worker slot on tcode and does not count toward the load gate.
- When a cloud worker starts, the coordinator posts the cloud thread or session id in a comment on the issue, so the worker can be resumed and its transcript found.
- A cloud worker opens its draft pull request the normal way. After that, the pull request follows the usual columns and gates: review, Auto Review, the tests, Staging, Human Review, Ready, and the merge. The Agent field and the `cloud` label change only which worker does the work and where it runs.
- The stall and live-worker checks treat a running cloud run as a live worker, although it has no tmux window.
- When a card returns for rework, the same agent and the same place do the rework. A cloud worker is resumed by its recorded thread or session id, not replaced by a local Claude worker.
- The tools copy the `cloud` label from the issue onto its pull request, like `fast-track`. When the pull request opens, the swarm copies the Agent value of the issue card onto the pull request card.
- A change of the Agent field or the `cloud` label after the worker started does not switch the running worker.

**The Runner and Worker fields.** The Runner field (tmux or cursor-cloud) and the Worker field are a record that the swarm writes at launch: where the worker ran, and its session. The Agent field and the `cloud` label are the request: which worker to start. The two pairs stay separate.

**At Done.** When an item reaches Done, the swarm removes the `cloud` label from it, and any old `agent:<name>` label, together with `fast-track`, `blocked`, and `slow-track`. The Agent field stays as it is, as a record of which agent did the work. An item that is canceled keeps its labels.

**Which boards.** The Agent field exists on every board, so each board looks the same. Only a board whose swarm config enables an agent route starts a cloud or non-Claude worker. On every board, also one with no route enabled, local pickup skips a card marked for the cloud or for another agent, so it never starts the wrong worker. A tracking-only board starts no worker at all, so the field and the label start nothing there, unless a card opted in to a swarm worker.

**The old `agent:<name>` labels.** The Agent field replaces the `agent:<name>` labels. When the Agent field exists on a board, the board bot sets the field of each card that has an `agent:<name>` label to that name, and then removes the label from the card. Until then, the swarm reads an `agent:<name>` label as a fallback. The label definitions stay in the repository. The `runner:cloud` label was already renamed to `cloud`.

### Stop the line: the methodology board comes first

<!-- rule:workflow-stop-the-line -->
<div class="rule-note" id="rule-workflow-stop-the-line"><a class="rule-id" href="#rule-workflow-stop-the-line">workflow-stop-the-line</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/259" title="Reason">Reason #259</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/board.py#L506" title="Implementation">board.py:506</a></div>
<!-- /rule -->

This rule is from 2026-12-07 (methodology issue #259).

The swarm is a production line. When something goes wrong on the line, we stop the line and fix the process before we continue. A methodology ticket is a fix to the process. So the methodology board (Project 6) must have almost nothing open at any time.

When the swarm picks the next ticket across boards, it uses this order:

1. Tickets on the methodology board (Project 6).
2. Fast-track tickets on the other boards.
3. Regular tickets on the other boards.

- The order applies to every place where the swarm chooses between boards: the cross-board fill of free worker slots and the launch order.
- A methodology ticket does not get the `fast-track` label automatically. The rule is a selection order between boards. It does not change the labels.
- Within the methodology board, the usual pick order still applies: the active fast-track ticket, then milestone, then the lowest number.
- A `slow-track` ticket on the methodology board still waits while slow-track pickup is off.
- The rule changes only the order of work. It does not change the quality bar. A methodology ticket must pass every gate.

## Board columns

<!-- rule:workflow-board-columns -->
<div class="rule-note" id="rule-workflow-board-columns"><a class="rule-id" href="#rule-workflow-board-columns">workflow-board-columns</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/33" title="Reason">Reason #33</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

| Column | Holds | Who moves the card in |
|---|---|---|
| Inbox | Items that are out of the flow for now. After launch, new tickets from customers. A sandboxed agent reviews each ticket, does the steps to see the problem (if there is a problem), and suggests what to do. Issues with the `work2` label stay here, even when they have a linked pull request | All |
| Triage | Open issues only. New issues arrive here, including tickets that are not yet worked out. Nothing enters Backlog until the ticket is right. The manager agent reviews each new one that does not have the `human-review` label, usually the same day, and moves it to Backlog, merges it into a duplicate, or closes it. An issue with the `human-review` label stays here until the human reviews the design and moves it to Backlog. Bots must never move that issue out of Triage. An untagged issue also stays here when it needs real input from the human: a decision about product direction, spending money, or a security trade-off. That issue carries a one-line question for the human. See [The human-review label: two checkpoints](#the-human-review-label-two-checkpoints) | Coordinator (in), manager agent (out, no label), human (out, `human-review`) |
| Discuss | Issues that need careful thought or a conversation. They wait here so that simple Triage items move first | Human |
| Backlog | Open issues only. Each one has an approved plan, but it is not in the current sprint. Workers can take these lower-priority issues when they have time | Human or coordinator |
| Active | Open issues only. Each one is assigned to the swarm, does not have the `work2` label, and has exactly one open linked pull request in a flow column (In Progress, Auto Review, Needs Input, Staging, Human Review, or Ready). The number of cards in Active equals the number of pull requests in those flow columns that belong to issues without the `work2` label. A pull request that closes several Active issues counts once for each of them. See [One pull request for several issues](#one-pull-request-for-several-issues) | Coordinator |
| In Progress | Draft pull requests for active issues. A worker works on each one now | Coordinator |
| Auto Review | Pull requests that are marked ready. The worker is finished, and the automated, adversarial reviewer runs. When the review is clean and the post-check passes on the current head, the pull request keeps waiting here for the Staging place. Its MinBot pass comment on the exact head shows that it waits. A change that a person can see also stays here during the preview check | Coordinator |
| Staging | The Staging place. It holds zero or one pull request: the one that the swarm is now putting on staging. In this column the swarm runs the tests on the exact head, merges the pull request into pre-staging (main plus every pull request in Human Review and in Ready), smoke-tests the result, redeploys staging from the pre-staging that passed, and runs the gate. The card leaves as soon as that is done: to Human Review when the pull request has the `human-review` label, otherwise to Ready. A failure sends the card to In Progress. This column was formerly named Pending. See [The Staging place](#the-staging-place) | Coordinator, from Auto Review |
| Human Review | Finished pull requests that have the `human-review` label and are already on the staging environment. They wait on the human to test them there. There is no cap and no slot count. The human approves a pull request by moving its card to Ready, never by pressing merge. Every pull request in this column merges cleanly with main and with every other pull request in this column. See [Staging-first review](#staging-first-review) | Coordinator (in), human (out) |
| Ready | Finished pull requests that are on the staging environment and wait on the manager agent of the board to review them there and merge them to main. A pull request without the `human-review` label comes here from Staging. A pull request with that label comes here only when the human moves its card from Human Review. That move is his approval. When a card enters Ready, the swarm script wakes the manager agent with a plain HTTP call. The manager agent merges to main right away. At most one pull request without the `human-review` label is in Staging or Ready at a time. See [Staging-first review](#staging-first-review) | Coordinator (from Staging), human (from Human Review) |
| Done | Pull requests that are merged to main | The manager agent, or the board on merge |
| Needs Input | Draft pull requests where the worker needs more information. The latest comment is a question from the worker or the coordinator that a human must answer. Examples: a missing decision, configuration, credential, or service. A comment alone does not move the card, except when it is the human's answer to that question. When the human answers that question in a comment on the pull request or the issue himself, that comment is his answer. The coordinator picks it up, acts on it, and moves the card on. It does not ask the same question again in chat, and it does not leave the card stuck. A comment that is not an answer does not move the card. The human can also move the card out | Coordinator (in), coordinator or human (out) |
| Blocked | Issues and pull requests that wait only on other tickets that did not land yet. Each one has a native "blocked by" relationship to each blocker and the `blocked` label. A blocked card never starts, and the merge gates skip it. When its last blocker lands, the unblock step removes the label and moves an issue to Backlog and a pull request to In Progress. This column was formerly named Parked. It is not the same as [parking a worker session](#park-a-worker-session). See [dependencies.md](dependencies.md) | Coordinator (in), unblock step (out) |
| Deferred | Work that the team put off on purpose. Issues and draft pull requests wait here until a person moves them back. It is a hold column, not a step in the loop. An idea for later goes here with the `idea` label | Human or coordinator (in), human (out) |
| Canceled | Closed pull requests that will not merge. This is an error state: work started that must not have started | Human or coordinator |

The Staging column was formerly named Pending, and the Blocked column was formerly named Parked. The board option ids did not change, so no card lost its status. Tools must match the option id, not the name. The old meaning of Parked ("we decided not to merge it yet") is retired.

A board can start with a smaller set of columns than this table. It must still have a Triage column. New open issues go in that column. Triage is also the holding area for tickets that are not yet worked out. Nothing enters Backlog until the ticket is right. The manager agent triages issues that do not have the `human-review` label. An issue with that label stays in Triage until the human reviews the design and moves it to Backlog. Bots must never move it out. An untagged issue stays there when it needs real input from the human, or when it is not yet worked out. This is true on every board, including the board that tracks this methodology. Finished pull requests that wait on the human stay in Human Review. Other finished pull requests that wait on a merge stay in Ready. Draft pull requests that wait on an answer stay in Needs Input. See [The human-review label: two checkpoints](#the-human-review-label-two-checkpoints).

The staging server always reflects current main plus every pull request in Human Review and in Ready, and the pull request that is in the Staging place. Every merge to main, including a merge by the manager agent from Ready, must get onto the staging server promptly. After each of those merges, the pull requests in Human Review are re-updated against the new main so they stay ready to merge cleanly. Staging is never taken down for a build and never lags. The swarm builds the next staging in pre-staging, tests it there, and then redeploys staging fast. A rejected pull request may stay on staging for a short while, as long as it breaks nothing. See [Pre-staging and the staging redeploy](review.md#pre-staging-and-the-staging-redeploy).

When you move a card to Auto Review, also mark the pull request ready. When you move a card back to In Progress or Needs Input, also change the pull request to a draft.

A comment alone does not move a ticket, except when it is the human's answer to an open question. When the human answers an open question, for example one in Needs Input, by commenting on the pull request or the issue himself, that comment is his answer. The coordinator must pick it up, act on it, and move the card on. It must not ask the same question again in chat, and it must not leave the card stuck. A comment that is not an answer does not move the card.

A comment from the human on a pull request in Human Review does not move the card. The human can come back later and add more comments. Only a column move starts the next step from Human Review:

- Human Review to In Progress means that the human rejected the change. The human first writes a comment that says what is wrong, then moves the card. Only comments that were posted before the move go to the worker. The coordinator sends them to the worker, and the loop goes back to the fix step.

- Human Review to Ready means that the human approved the change. It is the only approval signal. The human does not merge to main. The swarm wakes the manager agent, which merges the change from Ready.

- Ready to In Progress means that the manager agent sent the change back. It writes a comment first, then moves the card. The coordinator sends the comments to the worker, and the loop goes back to the fix step.

- Needs Input to In Progress means that the questions are answered. The coordinator sends the answers to the worker, and the worker continues the work. The coordinator makes this move when the human's comment is the answer, or when the human moves the card.

Automation must act directly on these column-move events.

Discuss is a side column. It is not a step in the loop. It holds issues that need careful thought or a conversation. They wait here so that simple Triage items move first. The coordinator does not start a worker for a Discuss item. It does not count a Discuss item as waiting on the human. The human writes comments on the issue. The agent then writes the issue body again to agree with the answers. This continues until the issue is ready for Backlog or Active. Agents do not move the card forward themselves. On a board that also has Inbox and Triage, Discuss is after Triage and before Backlog. It has a place in the column sequence because an issue that leaves it goes to Backlog or Active.

### Keep the columns in progression order

<!-- rule:workflow-column-order -->
<div class="rule-note" id="rule-workflow-column-order"><a class="rule-id" href="#rule-workflow-column-order">workflow-column-order</a> <a class="rule-reason octicon-issue-opened" href="https://github.com/tangentcode/methodology/issues/432" title="Reason">Reason #432</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Keep the board columns in the order in which a card moves through the workflow, from left to right. Do this each time you add, rename, or remove a column. A person who reads the board from left to right then sees the path of a card.

The rule applies in two places:

- The options of the Status field in the GitHub Project.
- Each board view that shows the columns, such as the Kanban view and the Table view of the swarm.

For example, a board with staging and a merge queue has this main sequence:

`Inbox -> Triage -> Discuss -> Backlog -> Active -> In Progress -> Auto Review -> Human Review -> Pre-Merge -> Merge Queue -> Merging -> Ready -> Done`

- **Side states.** Needs Input, Blocked, Deferred, and Canceled are hold or side states. Keep them together in one group, after Done. Do not put them between the steps of the main sequence. Use the same group on every board.
- **A smaller set of columns.** A board that does not have all these columns keeps the others in the same sequence. For example, on a board with no Merging column, Ready is immediately before Done. A board with a Staging column has it between Auto Review and Human Review.
- **A new column.** Put it between the step that a card comes from and the step that the card goes to. Do not leave it at the end of the list, where a tool usually adds it.
- **A renamed column.** If the new name means a different step, move the column to the place of that step.
- **Keep the option ids.** When you change the options through the GitHub API, read the current options first, then send the full list in the new order. Include the `id` of each existing option. The list that you send replaces the old one, and an option without its `id` can clear the Status of its cards.
- **Check all the views.** After the change, compare the Status options and each board view with the sequence. A view with its own column order in code needs its own fix.

The reason is [tangentswarm #892](https://github.com/tangentcode/tangentswarm/issues/892). Ready was before Merging on the board, but it belongs between Merging and Done.

### Issues and pull requests on the board

<!-- rule:workflow-issues-and-prs -->
<div class="rule-note" id="rule-workflow-issues-and-prs"><a class="rule-id" href="#rule-workflow-issues-and-prs">workflow-issues-and-prs</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/319" title="Reason">Reason #319</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Each pull request card must have a Status. Set a new card to In Progress if the pull request is a draft or still gets pushes. If not, set it to Auto Review and request a review. Never leave the Status empty.

Issues and pull requests use different columns. Issues go in Inbox, Discuss, Triage, Backlog, Active, Blocked, and Deferred. Pull requests go in all the columns from In Progress to Canceled, and in Blocked and Deferred. Do not remove an issue card when a pull request links it. If the issue does not have the `work2` label, it moves to Active and stays there while that pull request is open in a flow column. Issues with the `work2` label stay in Inbox, even when they have a linked pull request. The pull request of a `work2` issue still moves through the flow columns in the usual way. It does not move the issue out of Inbox, and it does not count toward the Active total. When the manager agent or the human merges a pull request of an Active issue, close the issue, move it out of Active, and delete the branch. When the manager agent or the human merges a pull request of a `work2` issue, close the issue in Inbox and delete the branch. When the blocker of a waiting pull request merges, the unblock step lifts the hold, and the coordinator updates the pull request. See [What happens on merge](dependencies.md#what-happens-on-merge). That pull request can then take its turn at the Staging place, when it merges cleanly, by `git merge-tree`, with main, every Human Review pull request, and every Ready pull request.


The manager agent approves an issue by a move of the issue to Backlog. The human can also approve an issue in a Triage comment, or by a move of the issue to Active or to Backlog. A move to Active, with no comment, is sufficient approval to start the worker. A move to Backlog approves the plan, but does not start the worker yet.

When the coordinator starts a worker, the worker pushes a first commit on its branch. Then the coordinator assigns the issue on the Project 4 card or as the assignee, and opens a draft pull request from that branch, with a closing link such as `Fixes`. It copies the labels and the milestone of the issue onto the pull request. It does not add a `swarm` label. Then the issue card stays in Active, or moves to Active, and the worker continues. After the pull request is open, the issue is never in Active without that link. A "Part of" mention is not a closing link. A Dependabot pull request needs no closing link. The author decides (`dependabot[bot]`). Every other step is the normal flow.


If the issue has open questions when the human moves it to Active, the worker takes the default or recommended answer and builds it. It does not ask the human again for those questions. It states which default it took in the pull request body. The card does not go to Needs Input for those questions.

Active holds only open issues that are assigned to the swarm, that do not have the `work2` label, and that have exactly one open linked pull request in a flow column (In Progress, Auto Review, Needs Input, Staging, Human Review, or Ready). The number of cards in Active equals the number of pull requests in those flow columns that belong to issues without the `work2` label. A pull request that closes several Active issues counts once for each of them. A pull request of a `work2` issue still moves through the flow columns, but it does not have an Active issue card and it does not count in that total. A pull request in a flow column belongs to exactly one Active issue, unless it meets a condition in [One pull request for several issues](#one-pull-request-for-several-issues). Then all of the issues that it closes are in Active, except an issue with the `work2` label, which stays in Inbox. An Active issue has only one pull request in a flow column at a time. If a follow-up must run at the same time as the first change, make the follow-up a separate issue. The pull request card of an Active issue moves through the flow columns. Do not move the issue card through those columns. Do not remove the issue from the board while that linked pull request is open.

When the issue no longer has exactly one open linked pull request in a flow column, it goes out of Active. If a pull request used `Fixes` (or an equivalent closing phrase) and GitHub closed the issue, the issue card goes to Done. If the issue is still open, it goes back to Triage or Backlog, as necessary.

An issue without a pull request never goes in Auto Review, Staging, Human Review, or Ready. The only time it is in Active without a pull request is the short interval after the human moves it there and before the coordinator opens the draft pull request. If an issue waits on the human and is not in Active, write a question on it and put it in Triage. Do not move it into a pull-request column. An issue in Discuss stays in Discuss. Blocked items stay in Blocked until the unblock step lifts them. Issues with the `work2` label stay in Inbox.


```mermaid
flowchart LR
    T[Triage] -->|human decides in a comment, brief written| B[Backlog]
    T -->|human moves the issue to Active| AC[Active]
    B -->|assigned to the swarm, draft PR opened| AC
    AC -.->|PR card starts here| IP[In Progress]
    IP -->|worker asks a question| NI[Needs Input]
    NI -->|human moves the card to In Progress| IP
    IP -->|coordinator pre-check passes| AR[Auto Review]
    AR -->|P1 or P2 finding| IP
    AR -->|clean, post-check passes, the Staging place is free| S[Staging]
    S -->|tests red, conflict, smoke test or gate fails| IP
    S -->|head changed| AR
    S -->|no human-review label| R[Ready]
    S -->|human-review label| HR[Human Review]
    HR -->|human comments, then moves the card| IP
    HR -->|human moves the card: approved| R
    R -->|manager agent sends it back| IP
    R -->|manager agent merges to main| D[Done]
```

The issue card stays in Active while its pull request is open in a flow column. The pull request card moves through In Progress, Auto Review, Needs Input, Staging, Human Review, and Ready.

### The board as a Petri net

The picture above shows the same board as a Petri net, drawn top to bottom. Columns are circles, steps are bars, and a card is a token that moves through the steps. Work comes in at the top and leaves at the bottom, in Done or Cancelled. Launch needs both a Backlog card and a free worker slot, so the slot is drawn as a circle of its own.

The net follows the pull request. It leaves out the Active column, which holds the issue's card while its pull request is in a flow column. Four steps send work back to In Progress: a Codex finding, a failed staging gate, a human rejection in Human Review, and the manager agent sending a pull request back from Ready. A worker slot is taken at launch and given back at merge. The picture shows routes only. It does not count cards, so the two limits stay rules of the swarm: Staging holds one pull request, and an unlabelled pull request is merged to main before the next one enters Staging. The Petri-net panel of the swarm site should draw this same net. The source of the picture is `diagrams-src/petri.py`; edit its tables and run it again when the columns or steps change.


### The Staging place

<!-- rule:workflow-staging-place -->
<div class="rule-note" id="rule-workflow-staging-place"><a class="rule-id" href="#rule-workflow-staging-place">workflow-staging-place</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/211" title="Reason">Reason tangentswarm#211</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/stagingplace.py#L1" title="Implementation">stagingplace.py:1</a></div>
<!-- /rule -->

<a id="the-ci-column"></a>

This rule is from 2026-12-05, from the decisions of the maintainer at 2:54 PM and 3:02 PM ET. It replaces the CI column of 2026-12-04. The test rules of that column continue here.

The Staging column holds zero or one pull request: the one that the swarm is now putting on staging. A board whose repos have no tests for the swarm to start skips the test step.

- **Entry.** Only from Auto Review. Everything that the coordinator checks before staging must already be true on the current head: not a draft, no open question, no conflict with main, a clean automated review with no open thread, the post-check passed, and the preview check passed when a person can see the change. The waiting pull requests stay in Auto Review. The order is the same as in every other queue: the active fast-track ticket, then the milestone, then the lowest pull request number. Fast track gets the next free place. It never stops a run that is already going.
- **One at a time on the AI path.** A pull request without the `human-review` label enters only when no other pull request without that label is in Staging or in Ready. A pull request with the label enters whenever the Staging column is empty. Nothing pools up.
- **Tests.** The coordinator starts the tests with a program and not an agent. The program runs each test workflow on the branch of the pull request with a manual run (`workflow_dispatch`). It records the pull request, the branch, the head, and the time. It looks up the runs by the recorded head SHA. It does not use the pull request check list, because a manual run is attached to the branch and to the commit, not automatically as a pull request check. A skipped run that came from a pull request event does not count, even if it is the newest check of that name. A result for another head does not count. A workflow that the path filters skip for this change does not apply and does not block. Each workflow that applies needs a green manual run on the head. A skipped run of such a workflow is not a pass.
- **Red.** A failed, canceled, or timed-out run sends the card to In Progress, and the pull request becomes a draft. The coordinator comments one time for that head. The comment names the failed job, links the run, and quotes the end of its log. The worker gets the same text. There is no automatic second try. The place is free at once.
- **Merge into pre-staging.** When the tests are green, the swarm merges the pull request into pre-staging on top of main, every pull request in Human Review, and every pull request in Ready. The merge refuses on a conflict or on conflict markers. A pull request that does not merge cleanly goes to In Progress, and its worker makes the next version branch. See [Next-version branches](#next-version-branches).
- **Smoke test.** A quick smoke test of the merged result runs in pre-staging before every staging deploy. If it fails, the card goes to In Progress with the failure, and pre-staging is built again without this pull request.
- **Staging redeploy.** Only a pre-staging that passed is deployed to staging, as a fast swap, and the swarm confirms the served `.deploy-sha`. See [Pre-staging and the staging redeploy](review.md#pre-staging-and-the-staging-redeploy).
- **Gate.** The coordinator runs the gate in [review.md](review.md#the-gate-at-staging-entry) on the same head.
- **Leaves.** The card goes to Human Review when the pull request has the `human-review` label. Every other card goes to Ready. The place is free at once.
- **The head changes.** If the pull request has a new head while it is in the Staging place, the swarm stops the run, removes the pull request from pre-staging, and the card goes back to Auto Review. A result for the old head is ignored, even when it is green.
- **A run that does not finish.** Each test job has its own time limit of 25 minutes, so a hung test ends as a red result. If a run does not start or does not report within 35 minutes, the coordinator cancels it and starts the same workflows one more time on the same head. If that also gives no result, the card stays in the column, and the coordinator tells the maintainer which cards wait behind it. See [Checks that do not finish](review.md#checks-that-do-not-finish).
- **Labels.** There is no `run-ci` label, and there is no CI column. Bots must not invent a replacement.

The CI column of 2026-12-04 (7:19 PM ET, confirmed at 8:11 PM ET) is retired. A pull request now goes to staging only after its tests pass, and the Staging place already holds zero or one pull request, so a second one-card column would only add a hand-off and a place to wait. The tests do not check the merge itself. The maintainer said so: "we're not actually testing the merge". The smoke test of the merged result covers that.

### The issue and its pull request are in the same repo

<!-- rule:workflow-same-repo -->
<div class="rule-note" id="rule-workflow-same-repo"><a class="rule-id" href="#rule-workflow-same-repo">workflow-same-repo</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/121" title="Reason">Reason #121</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/p6launch.py#L361" title="Implementation">p6launch.py:361</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

An issue and the pull request that fixes it must be in the same repo. A closing link across repos, such as `Fixes owner/repo#N`, does not close the issue in the way that the swarm expects. Example: tangentswarm #107 stayed open in Active after methodology #111 merged.

If the work of an issue belongs in a different repo:

- Close the first issue with a link to a new issue in the correct repo.
- Launch the pull request from that new issue.
- GitHub can transfer an issue to a different repo in the same organization. If the transfer keeps the Project card, a transfer is permitted instead of a close and a new issue.

The swarm enforces this rule in two places:

- The launcher of the methodology board (Project 6) refuses to launch a worker if the pull request would be in a different repo from its issue. It tells why.
- Backstop: when a pull request merges and closes an issue of a different repo on the same board, the swarm closes that issue and moves its card to Done.

### Move cards without a lost step

<!-- rule:workflow-move-cards -->
<div class="rule-note" id="rule-workflow-move-cards"><a class="rule-id" href="#rule-workflow-move-cards">workflow-move-cards</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/7" title="Reason">Reason #7</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

When a card leaves In Progress, the swarm parks that pull request's worker session at once. See [Park a worker session](#park-a-worker-session).

To go into Auto Review is one action: move the card, mark the pull request ready, request an automated review of the current head, and record the head that you sent for review. A card in Auto Review without a review request or a review on its current head is a stall. A card whose review of the current head is clean, with a post-check and a MinBot pass comment on that head, and that waits for the Staging place, is not a stall. Staging-place waits that last too long are a stall that the coordinator reports. A change that has used 10 Codex rounds without a clean pass does not go back to Auto Review. The coordinator moves the pull request to Needs Input. It does not start the post-check. See [Round limit](review.md#round-limit) and step 7 of the loop.

Sometimes the automation does not do a step because the worker is busy. Then it records the delayed step, with the pull request, the head, and the time. It is retried on later webhook events and on the `swarm-promoted` poll, until the worker is idle or a newer push replaces the delayed step. Then it does the delayed step on the current head. Those later passes also look at In Progress cards, not only at Auto Review cards. An idle worker whose head is newer than its last review goes through the pre-check and into Auto Review. If the change has already used 10 Codex rounds without a clean pass, it goes to Needs Input instead. It does not go back to Auto Review, and the coordinator does not start the post-check.

A push after the head that the coordinator checked sends a Human Review or Ready card back to In Progress. The post-check of the coordinator names the commit that it checked. Thus it is easy to see an old pass.

## The human-review label: two checkpoints

<!-- rule:workflow-human-review-label -->
<div class="rule-note" id="rule-workflow-human-review-label"><a class="rule-id" href="#rule-workflow-human-review-label">workflow-human-review-label</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/324" title="Reason">Reason #324</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/advance.py#L6" title="Implementation">advance.py:6</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

<a id="the-human-review-label-two-checkpoints"></a>

This rule is from the maintainer, 2026-12-05, 7:53 PM ET: "there's two places where you want to intervene. One is to make sure the design is right, and that's what triage is for. And then two is to make sure the implementation is right, and that's what human review is for. And they're both controlled by the human review tag."

The `human-review` label marks two human checkpoints. It is not only a flag for the Human Review column.

**Design checkpoint.** An issue with the `human-review` label stays in Triage until the human reviews the design and moves it to Backlog. Bots and swarm automation must never move a `human-review` issue out of Triage on their own. During that review, the human may also remove the label. Then the implementation goes on the AI path and does not stop in Human Review.

**Implementation checkpoint.** A pull request with the `human-review` label goes from Staging to Human Review. The human tests it on staging and approves it by moving the card to Ready. He never presses merge. This part of the rule did not change. The approval removes the label: when the human moves the card from Human Review to Ready, the swarm removes the `human-review` label from the pull request and from every issue it closes. Later commits on the pull request, for example a merge from main or a fix, then go from Staging to Ready like any pull request without the label, with no second stop in Human Review. Only the human's own move removes the label. A move into Ready by the swarm removes nothing (tangentswarm#472). See [Staging-first review](#staging-first-review) and [Human Review and Ready](review.md#human-review-and-ready).

**Issues without the label.** The manager agent of the board approves them from Triage into Backlog itself. It merges duplicates and closes issues that are not worth doing. It asks the human only for real input: a decision about product direction, spending money, or a security trade-off.

**Triage holds unfinished tickets.** A ticket that is not worked out yet stays in Triage until it is. Nothing enters Backlog until the ticket is right. Any design-phase human review happens in Triage.

The maintainer still decides who gets the label. Normally the manager agent of the board adds it to the issue at triage time, either because the maintainer told it to or, for a large pile of tickets, because the maintainer asked it to decide for itself. If the manager agent adds the label, it leaves the issue in Triage for the design review. The tools then copy the label from the issue onto the pull request, like `fast-track`.

## Triage

<!-- rule:workflow-triage -->
<div class="rule-note" id="rule-workflow-triage"><a class="rule-id" href="#rule-workflow-triage">workflow-triage</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/61" title="Reason">Reason #61</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Every board has a Triage column, including the board that tracks this methodology. New issues, complaints, proposals, and new rules go in Triage. Triage is also the holding area for tickets that are not yet worked out. A ticket that is not worked out yet stays here until it is. Nothing enters Backlog until the ticket is right. Any design-phase human review happens here. See [The human-review label: two checkpoints](#the-human-review-label-two-checkpoints).

The manager agent of the board triages issues that do not have the `human-review` label. It approves a sensible issue into Backlog, merges duplicates into one issue and closes the others as duplicates, and closes an issue that is not worth doing, all without asking the human. The human is asked only for real input: a decision about product direction, spending money, or a security trade-off. An issue that waits for that kind of decision stays in Triage with a one-line question for the human. An approval that only confirms a sensible change is not a decision for the human.

An issue with the `human-review` label stays in Triage until the human reviews the design and moves it to Backlog. Bots and swarm automation must never move that issue out of Triage on their own. During that review, the human may also remove the label.

The manager agent triages like this:

1. It groups the issues that ask for the same thing. It keeps the clearest or broadest one, copies the useful details of the others into it in a comment, and closes the others as not planned with the comment "Duplicate of #N".
2. It moves each sensible issue that remains to Backlog, except an issue with the `human-review` label, and except a ticket that is not yet worked out. Before it moves a parser, tree, or media issue, it fills in the `## Variants` list of that issue. See [Variants for parser, tree, and media changes](briefs.md#variants-for-parser-tree-and-media-changes). A `fast-track` label is added only when the human says to ship it, or when the issue is a fix for a stall of the flow.
3. It closes an issue that is not worth doing, with a short reason.
4. It leaves an issue in Triage when the human must decide, and writes the one-line question on the issue. It also leaves every `human-review` issue, and every ticket that is not yet worked out.

When the manager agent merges or closes issues this way, it tells the human once, in a short list. It does not ask first.

Finished pull requests that wait on the human stay in Human Review. Other finished pull requests that wait on a merge stay in Ready. Draft pull requests that wait on an answer stay in Needs Input.

New issues and complaints go into Triage. A feature request title says what the thing should do, and uses "should". Example: "PTW mouse back button should undo the last annotation while dictating". A plain present-tense title is a bug report: a complaint about current behavior. The pull request that implements a feature is titled as an imperative. Example: "Make the back button undo the last annotation while dictating". See [working-agreements.md](working-agreements.md#issue-and-pull-request-titles).

Each issue must give the code context for the related component and tell why the problem occurs. It must give two to four numbered fix options with a recommendation. A symptom and the expected behavior are not sufficient. The maintainer must be able to select with one comment.

Each issue must also include a mockup of how the change should look or work, whenever that is possible. Whoever writes the issue does the mockup. The usual form is a heading `## Screenshot / mockup` near the top of the body, then a PNG of the wanted UI or of today versus wanted, with alt text, and a short caption that starts "Mockup, not staging." The caption says what is made up and what the picture shows. When a picture is not the right form, use a mermaid diagram or a text sketch. An agent with no browser attaches the PNG as [Attach an image with no browser](tooling.md#attach-an-image-with-no-browser) tells. If a mockup is not possible, say why. Examples: [platform #506](https://github.com/tangentcode/platform/issues/506) and [platform #498](https://github.com/tangentcode/platform/issues/498).

Work starts as an issue in Triage. If the issue has the `human-review` label, it stays there until the human reviews the design and moves it to Backlog. Otherwise the manager agent decides it, or writes options in a comment on the issue when the human must decide. The human decides in a comment, or by a move of the issue to Active or to Backlog. A comment is the instruction for what to build. Edits to that comment also count. The coordinator sends the comment of the human to the manager agent. A move to Active, with no comment, is sufficient approval to start the worker.

Then the manager agent does one of these:

1. It writes its questions on the issue and keeps the card in Triage, unless the human already moved the issue to Active.
2. It writes a brief and moves the card to Backlog, unless the human already moved the issue to Active. The coordinator starts a coding worker from that brief. The branch of the worker starts from main, and the base of the pull request is main.

If the human moves the issue to Active while questions are still open, the worker does not wait. It takes the default or recommended answer, builds that answer, and states the default in the pull request body. The card does not go to Needs Input for those questions.

Blocked items stay in Blocked until their last blocker lands. See [dependencies.md](dependencies.md). Product choices belong to the manager agent. The coordinator does not make product choices.

### Umbrella and tracking issues

<!-- rule:workflow-umbrella-issues -->
<div class="rule-note" id="rule-workflow-umbrella-issues"><a class="rule-id" href="#rule-workflow-umbrella-issues">workflow-umbrella-issues</a> <a class="rule-reason octicon-issue-opened" href="https://github.com/tangentcode/methodology/issues/410" title="Reason">Reason #410</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Every issue on the board must ask for a concrete change. Do not file umbrella or tracking issues ([methodology #410](https://github.com/tangentcode/methodology/issues/410)). An umbrella issue, also called a tracking issue, only tracks other tickets. It does not ask for a change of its own, so it has no place on the board. An issue whose only content is a list of open native sub-issues is also an umbrella.

Before this change, [methodology #401](https://github.com/tangentcode/methodology/issues/401) kept umbrella issues in Backlog with a `tracking` label and told triage and workers to skip them. That did not work. [platform #836](https://github.com/tangentcode/platform/issues/836), the umbrella of the TS backend port, got two pull requests: [platform #1099](https://github.com/tangentcode/platform/pull/1099) and [platform #1150](https://github.com/tangentcode/platform/pull/1150). Neither pull request had anything to change, and each asked the human the same question in Needs Input. The human closed platform #836 and platform #1150. The `tracking` label is retired.

- **Group work with something that is not an issue.** To group related tickets, use a milestone, a label, or a plan document. Do not use an issue for this.
- **Split real work into actionable issues.** For a large goal, write one issue for each concrete change. When the order of the changes is important, link the issues with native "blocked by" relationships. See [dependencies.md](dependencies.md).
- **Close an umbrella that gets onto the board.** The manager agent does not keep an umbrella open in Backlog or in any other column, and does not write a brief for it. It moves each real piece of work into its own actionable issue, puts the list of tickets in a milestone, a label, or a plan, and closes the umbrella as not planned.
- **No worker and no pull request.** An umbrella never gets a worker, a brief, or a pull request. A pull request never has a closing link to an umbrella.
- **A worker that gets an umbrella by mistake.** The worker does not change code and does not call `needs_input`. It writes one comment on the pull request that says the issue is an umbrella, and reports done. The coordinator closes the pull request with no merge, and the manager agent closes the umbrella as above.

### One pull request for several issues

<!-- rule:workflow-combined-pull-request -->
<div class="rule-note" id="rule-workflow-combined-pull-request"><a class="rule-id" href="#rule-workflow-combined-pull-request">workflow-combined-pull-request</a> <a class="rule-reason octicon-issue-opened" href="https://github.com/tangentcode/tangentswarm/issues/988" title="Reason">Reason tangentswarm#988</a> <a class="rule-impl octicon-git-merge" href="https://github.com/tangentcode/tangentswarm/pull/990" title="Implementation">tangentswarm#990</a></div>
<!-- /rule -->

A pull request in a flow column belongs to exactly one Active issue. There are two exceptions. A pull request can close several Active issues when:

- **The issues are linked as parent and child, and the pull request closes both.** The link is a native sub-issue, or an item in the `Child issues` section of the parent. Sibling issues count only when the pull request also closes their parent.
- **The human or the board owner bot approved the combined scope.** The approval is one line in a comment on the pull request, and it names every issue: `Combined scope approved: #12, #13`. An issue that is added later needs a new line. `Combined scope not approved` ends the approval. The newest line wins.

Each issue that the pull request closes is taken by that pull request. All of them are in Active while it is open, except an issue with the `work2` label, which stays in Inbox. The launcher does not start a second worker for them, the sanity check accepts them, and the sweep does not move them to Backlog. Such a pull request counts once for each of its Active issues in the Active total.

Any other pull request with two or more Active issues goes to Needs Input. Split it, change the extra closing links to "Part of", or get the approval.

A closing link closes the issue at the merge. Close a parent only when the pull request completes it. When other child issues stay open, write "Part of" for the parent. A parent that only tracks other tickets is an umbrella, and no pull request closes it. See [Umbrella and tracking issues](#umbrella-and-tracking-issues).

### Story tickets and headline-driven design

<!-- rule:workflow-story-tickets -->
<div class="rule-note" id="rule-workflow-story-tickets"><a class="rule-id" href="#rule-workflow-story-tickets">workflow-story-tickets</a> <a class="rule-reason octicon-issue-opened" href="https://github.com/tangentcode/methodology/issues/79" title="Reason">Reason #79</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule is from 2026-11-15, and the human started it on 2026-12-20 ([methodology #79](https://github.com/tangentcode/methodology/issues/79)).

We use headline-driven design, also called press-release-driven design. Write the customer story first. Before we build a user-facing feature, we write what the customer will see: the benefit in plain words, and a mockup of the screenshot. Then what we ship has value for the end user, and each feature gives one announcement when it reaches production.

- **Story tickets.** Not every ticket is user-facing. A ticket with value that a user can see is a story ticket. It has the `story` label. The issue author or the manager agent adds the label at triage. Only a story ticket gets an announcement. The tools copy the label from the issue onto the pull request, like every other label. See [Milestones and labels](#milestones-and-labels).
- **Three documents.** A story ticket has three documents that go together:
  1. The issue: the discussion and the design, with the mockup. See [Triage](#triage).
  2. The announcement: the customer-facing text and the picture that we will publish.
  3. The pull request: the implementation.
- **The author writes the announcement first.** The author of the issue writes the announcement when the issue is written, before a worker starts. It has a headline, one or two sentences about the benefit in plain words, and the mockup. The author follows the style guide of the team. An editor bot can make the text better. The issue links its announcement.
- **Where the announcement lives.** Announcements are not issues. They live in the announcement home of the team, which publishes them to a feed or a blog. Anybody can see what is new at any time. [team-conventions.md](team-conventions.md#announcements) names our announcement home.
- **On release.** When the change of a story ticket reaches production, the swarm replaces the mockup in the announcement with a real screenshot of the preview site or the production site. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app). Then the announcement is ready to publish.
- **The human confirms each post.** An announcement is published only through the usual draft-and-confirm path: an agent writes the draft, and the human confirms it before it goes out. An agent does not post on its own.
- **Other tickets.** A ticket without the `story` label needs no announcement. A bug fix, a refactor, or a change to the tools is usually not a story ticket.

Example of an announcement, written before the work starts:

```
New: Undo with the back button
[mockup: outline view, back arrow highlighted, toast "Undid: moved 'Intro'"]
Pressing Back now undoes your last outline change, so you can explore freely.
```

## The loop

<!-- rule:workflow-the-loop -->
<div class="rule-note" id="rule-workflow-the-loop"><a class="rule-id" href="#rule-workflow-the-loop">workflow-the-loop</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/tick.py#L1" title="Implementation">tick.py:1</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

1. An issue goes into Triage. If it has the `human-review` label, it stays there until the human reviews the design and moves it to Backlog. Otherwise the manager agent writes options, or approves it into Backlog. The human decides in a comment, or by a move of the issue to Active or to Backlog.
2. The manager agent writes a brief, or it first asks questions on the issue in Triage. If the human moved the issue to Active, the coordinator starts a worker even when questions are still open. In that case the worker takes the default or recommended answer. The worker makes a branch from main, pushes a first commit, and stops.
3. The coordinator opens a draft pull request from that branch against main, with a closing link. It assigns the issue on the Project 4 card or as the assignee, copies the labels and the milestone of the issue onto the pull request, and moves the issue card to Active, or keeps it there. The pull request card moves to In Progress. After the pull request is open, the issue is never in Active without a link. If the worker took a default answer, the pull request body states which default it took. Then the worker pushes code with tests to the pull request.
4. The coordinator does its pre-review check (see [review.md](review.md)).
5. The coordinator marks the pull request ready, moves the card to Auto Review, and requests an automated review. The move out of In Progress parks the worker session. See [Park a worker session](#park-a-worker-session).
6. For each P1 or P2 finding, the coordinator changes the pull request to a draft, moves the card to In Progress, resumes the parked session, and sends the finding to the worker with the root-cause rule. The worker fixes the finding and pushes. The coordinator examines the fix, resolves the thread, and goes back to step 5.
7. After 10 Codex rounds without a clean pass, the coordinator does not request another review. It moves the pull request to Needs Input, with a question on the pull request that says it has had 10 Codex rounds without passing and lists the open findings. See [Round limit](review.md#round-limit).
8. When there are no more P1 or P2 findings, the coordinator does the post-review check. From this point, new feature requests go into a new pull request. See [New feature requests after a clean review](#new-feature-requests-after-a-clean-review). If the post-check passes, the pull request keeps its place in Auto Review and waits for the Staging place. If a person can see the change, it first goes through the preview check: the swarm deploys it on a preview site of the real app, checks the feature there, and takes the screenshots there. Only a pass keeps it in the queue. A fail sends it back to In Progress. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app). The coordinator does not merge it into the staging branch, deploy it, or run the gate yet.
9. When the Staging place is free, the coordinator starts the Staging step under the shared lock, as part of the cascade. See [The cascade](review.md#the-cascade). It takes the next clean pull request in the queue, in the order of the Staging place, and moves its card to Staging. Clean means it merges, by `git merge-tree`, with main, every Human Review pull request, and every Ready pull request. A pull request without the `human-review` label is taken only when no other pull request without that label is in Staging or in Ready. The tools cache that conflict map per head SHA. If necessary, the worker makes the next version branch. If the lock is busy, this step queues a rerun. The process that holds the lock drains that rerun before it exits.
10. For each change that a person can see, screenshots or frames go into the pull request description. They come from the preview check of step 8, not from an isolated component page such as a local Vite harness. Existing screenshots count, also from an older head. Do not take them again. The description also tells where and how to see the change. The Staging step checks that the body is complete before the card leaves Staging.
11. In the Staging place, the swarm runs the tests on the head, merges the pull request into pre-staging, smoke-tests the result, redeploys staging, and then runs the full gate in [review.md](review.md). See [The Staging place](#the-staging-place). If any step fails, the swarm removes the pull request from pre-staging and builds the staging that was there before. The staging server keeps serving all this time. The failed pull request goes back to In Progress with the reason, and the coordinator takes the next pull request in the queue. A gate that fails only on the screenshots (condition 7a) is a wait, not a failure. See [Screenshot waits](review.md#screenshot-waits).
12. When the gate passes, the card leaves Staging at once. A pull request with the `human-review` label goes to Human Review. Every other pull request goes to Ready. There is no slot to wait for, and no second full gate.
13. When a card enters Ready, by the cascade or by the human moving it from Human Review, the swarm wakes the manager agent of the board with a plain HTTP call. See [Who the tools wake](tooling.md#who-the-tools-wake). The manager agent reviews the change on staging and merges the head that was on staging to main right away, or it comments and moves the card to In Progress to send it back. In Human Review, the human tests the change on staging. He approves it by moving the card to Ready, and he does not merge. To reject it, he comments first, then moves the card to In Progress. Then the change goes back to step 6. A comment in Human Review does not move the card.
14. When a pull request leaves Ready, because it was merged or sent back, or leaves Human Review, the coordinator runs the cascade in one serial pass under the shared lock. See [The cascade](review.md#the-cascade). Every merge to main is put onto the staging server promptly, and the pull requests in Human Review are re-updated against the new main so they stay ready to merge cleanly. Then, if the Staging place is free, the coordinator takes the next pull request in the queue. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. If the lock is busy, it queues a rerun. The process that holds the lock drains that rerun before it exits.
15. Do not merge, deploy, or gate a pull request that waits in Auto Review for the Staging place, except in the Staging place itself, a pull in a [screenshot wait](review.md#screenshot-waits), and the follow-up evidence case in [Blocked work](#blocked-work). Only one pull request is in the Staging place at a time. Do not pre-merge waiting pull requests. Only the pull requests in Human Review are kept merged with each other in pre-staging. Do not run the full gate again on a pull request that is already in Human Review or in Ready. After a merge to main, check only that each Human Review pull request still merges with main, and send a merge-main relay only to the pull requests that conflict. See [After a merge to main](review.md#after-a-merge-to-main). If the manager agent or the human rejects a pull request, the next rebuild of pre-staging leaves it out.
16. The human does not wait for a slot. A pull request with the `human-review` label enters Human Review as soon as it passes the Staging place. The human tests it on staging and moves the card to Ready or to In Progress. The manager agent does not need to be told when Ready is empty.

A webhook event does not run the gate for a draft pull request, or for a pull request that waits in Auto Review for the Staging place. The hook makes those checks before it makes any API call. It also ignores repeated CI events for the same head. The hook uses the API quota of the bot app. It falls back to the human account only when the app quota fails.

A Staging step (the merge into pre-staging, the smoke test, the staging redeploy, and the gate) takes one shared lock, `~/.cache/swarm-serial.lock`. Only one of these operations runs at a time. The cascade holds that lock for the whole run. If the lock is busy, the second caller queues a rerun. The process that holds the lock drains every queued rerun before it exits. Gate operations skip draft pull requests and pull requests that still wait in Auto Review. See [The cascade](review.md#the-cascade).

### New feature requests after a clean review

<!-- rule:workflow-new-requests-new-pr -->
<div class="rule-note" id="rule-workflow-new-requests-new-pr"><a class="rule-id" href="#rule-workflow-new-requests-new-pr">workflow-new-requests-new-pr</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/145" title="Reason">Reason #145</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/gatechecks.py#L508" title="Implementation">gatechecks.py:508</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule is from 2026-11-30 ([issue #145](https://github.com/tangentcode/methodology/issues/145)). After Codex passes a pull request, do not add new features to it. A clean Codex review of a head is a pass. A new feature request that comes after the pass goes into a new pull request.

On the pull request that passed, a worker can push only these changes:

- A fix for a finding of a later review layer: the post-check, the preview check, the gate, the manager agent, or the human. The fix stays in the scope of the issue.
- A fix for a new automated review finding.
- A rebase onto main, or a fix for a merge conflict.

A request for new behavior is a new feature request, also when it comes from the human or the manager agent, and also when it is small. The worker does not push it onto the passed pull request. It tells the coordinator. The coordinator opens a follow-up issue with the request and a link to the passed pull request, and that issue gets its own worker, branch, and pull request. The passed pull request continues through the loop without that change. If the request says that the passed change is wrong, it is a finding, not a new feature. Then the worker fixes it on the same pull request.

Why: on platform #614, Codex passed the pull request on 2026-11-27. On 2026-11-29 the worker added 11 commits of new features to it. Those commits caused most of its 7 review rounds, and the pull request got stuck.

The swarm tools must enforce the rule. When the tools relay a request to a worker whose pull request already has a clean Codex pass, the relay tells the worker to put new features into a follow-up pull request, and the coordinator files the issue. The code is [tangentswarm #179](https://github.com/tangentcode/tangentswarm/issues/179).

### Pull requests that do not target main

<!-- rule:workflow-non-main-base -->
<div class="rule-note" id="rule-workflow-non-main-base"><a class="rule-id" href="#rule-workflow-non-main-base">workflow-non-main-base</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/4" title="Reason">Reason #4</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The human can approve a change that targets another long-lived branch, such as a deploy tools branch. It follows the same loop. It skips only the steps that cannot apply. For a change that cannot go to staging, the check that its pull request names replaces the deploy conditions of the gate. An example is the test suite of the tools, run and recorded on the current head. "Can merge into main" becomes "can merge into its base". A skipped step never means that the loop stops. After a clean automated review, the coordinator still does its post-check. The pull request then waits for the Staging place. The coordinator runs the gate only in the Staging place.

Each pull request card gets a status in the same action that adds it to the board. A later pass of the webhook or the `swarm-promoted` poll finds each open pull request whose card has no status. It also finds each pull request whose latest automated review of the current head is clean but has no post-check after it.

## Definition of ready

<!-- rule:workflow-definition-of-ready -->
<div class="rule-note" id="rule-workflow-definition-of-ready"><a class="rule-id" href="#rule-workflow-definition-of-ready">workflow-definition-of-ready</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

An issue is ready for a worker when:

- The issue is approved. The manager agent moved it to Backlog, or the human decided what to build in a Triage comment, or moved the issue to Active or to Backlog.
- It gives the goal, the approach, and what is out of scope.
- It asks for a concrete change. It is not an umbrella that only tracks other tickets. An umbrella never gets a worker, and the manager agent closes it. See [Umbrella and tracking issues](#umbrella-and-tracking-issues).
- It has acceptance criteria that a person can check.
- For a parser, tree, or media change, it has a `## Variants` list with a row for each variant class. See [Variants for parser, tree, and media changes](briefs.md#variants-for-parser-tree-and-media-changes).
- It has the choices of the human in it, when the human made any. For an issue that the manager agent approved, it states that the manager agent approved it.
- The work is not started only to wait behind other work. Start new first-implementation work from Active issues so that the queue for the Staging place stays fed. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. See [Coding agent slots](review.md#coding-agent-slots).
- It does not depend on work that did not land, or it records each dependency as a native "blocked by" relationship with the `blocked` label. An issue with a blocker that did not land is not ready: it waits in Blocked. If its finished pull request still waits on that work, and that work is not yet in Staging, in Human Review, or in Ready, the pull request does not enter the Staging column. See [dependencies.md](dependencies.md).

## Definition of done

<!-- rule:workflow-definition-of-done -->
<div class="rule-note" id="rule-workflow-definition-of-done"><a class="rule-id" href="#rule-workflow-definition-of-done">workflow-definition-of-done</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

A change is done when:

- The manager agent merged it to main. For a pull request with the `human-review` label, the human first approved it by moving its card to Ready.
- Its tests passed on the final head, and the worker reported the counts.
- Each review finding is fixed at its root cause, and the neighboring cases have tests.
- For a parser, tree, or media change, each row of the `## Variants` list has a test, or a reason why it does not apply.
- It was merged into the staging branch, and staging was verified to serve it. If it changed something that a person can see, the pull request has screenshots or frames from the preview of the real app. Existing screenshots count, also from an older head.
- No review threads are open.

## Staging-first review

<!-- rule:workflow-staging-first -->
<div class="rule-note" id="rule-workflow-staging-first"><a class="rule-id" href="#rule-workflow-staging-first">workflow-staging-first</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/191" title="Reason">Reason tangentswarm#191</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/advance.py#L6" title="Implementation">advance.py:6</a></div>
<!-- /rule -->

<a id="just-in-time-review"></a>

This rule is from 2026-12-05, 2:54 PM and 3:02 PM ET. The maintainer decided it after he found that he spent his time on the Human Review column and still waited on merges. It replaces the two-slot Human Review rules of 2026-11-12 and 2026-11-13, the Final Review column of 2026-12-04, the CI column, and the pre-merging of Ready pull requests. See [What this replaces](#what-this-replaces).

**The route.** Finished work goes to staging first. A pull request goes from Auto Review to the Staging place when its tests pass and the swarm has it on staging. After Staging:

**The label decides, every time.** Michal clarified it on 2026-12-05 at 3:18 PM ET: "any issue that has been tagged with human review winds up there and goes there before it goes into ready." Every pull request whose issue or pull request carries the `human-review` label goes from staging to Human Review, and only then to Ready. This is true every time, with no exceptions and no cap on Human Review. The human moving the card to Ready is the approval. Only a pull request without the label takes the one-at-a-time path (staging, smoke test, the manager agent approves, merge to main). Several labeled pull requests can be in Human Review together. They are all on staging together, and they are kept conflict-free and current with main by the pre-merge rules.

- A pull request without the `human-review` label goes to Ready. The manager agent of the board reviews it on staging and merges it to main. The manager agent is a bot: minbot on the platform board, MethBot on the board of the methodology and the swarm.
- A pull request with the `human-review` label goes to Human Review, which is a gate before Ready. The human tests it on staging, where it is already deployed. He approves it by moving the card to Ready. He never presses merge. From Ready, the bots merge it.
- To reject a change, the human writes a comment first, then moves the card to In Progress.

**Why.** The old approval signal was the human pressing the merge button. That caused merge conflicts that other people had to clean up, and the human waited for a slot to open before the next pull request could enter Human Review. Now the signal is a card move. Staging holds what the human must test, and nothing waits for a slot.

**The AI path goes one at a time.** For a pull request without the `human-review` label, the order is: merge into staging, run the smoke test, the manager agent approves, and it merges to main at once. Only then does the next pull request of this kind enter the Staging place. They do not pool up on the staging server. The quick smoke test and the review of the manager agent are enough to merge. See [The Staging place](#the-staging-place).

**Human Review has no cap.** It holds every staged pull request that has the label and waits on the human. Every one of them must merge cleanly with main and with every other pull request in Human Review, and the swarm keeps them that way after each merge to main. This is the rule from 2026-11-30: the pull requests in Human Review never conflict with each other. The coordinator pre-merges only these pull requests, in pre-staging, with what the human is expected to approve. It does not pre-merge anything else. When a new pull request does not merge cleanly with a Human Review pull request, its worker makes the next version branch. See [Next-version branches](#next-version-branches).

**Staging stays up.** The staging server must reflect current main plus the pull requests in Human Review and in Ready, and the pull request that is in the Staging place. It must not go down, and it must not lag behind main. The swarm builds and smoke-tests the next staging in pre-staging, and only then redeploys staging fast. See [Pre-staging and the staging redeploy](review.md#pre-staging-and-the-staging-redeploy). The staging server already shows its list of git commits. That is enough for now.

Use independent pull requests when you can. A pull request is independent when it merges cleanly onto main, has no unmerged commits of another Human Review pull request, and merges cleanly together with each Human Review pull request.

Waiting is the cost to remove, not work. The pull requests that wait for the Staging place stay in Auto Review. The stall scan must tell a pull request that waits for its place from one that is stuck. See [Move cards without a lost step](#move-cards-without-a-lost-step). See [Coding agent slots](review.md#coding-agent-slots) and [Fast track](review.md#fast-track).

### What this replaces

- The two-slot Human Review fill and the Staging floor of two pull requests (rules of 2026-11-12, 2026-11-13, 2026-11-17, and 2026-12-04). Human Review has no cap, and Staging holds one pull request.
- The pre-merging of the top Ready pull request, with its `pre-merging` and `merge-ready` labels. Ready is no longer a buffer before staging.
- The separate Final Review column and its wake of the manager agent (2026-12-04 and 2026-12-05, tangentswarm #191). The manager agent now works from Ready, and the wake (tangentswarm #208, rewritten) happens when a card enters Ready.
- The CI column (2026-12-04, tangentswarm #203). The tests run in the Staging place.
- The rule that the human merges a Human Review pull request to main. The human approves with a card move.
- The cheap check and the promotion from Staging into a review column. The card leaves Staging as soon as the Staging step passes.

These rules keep their force: the gate conditions, the preview check and its screenshots, fast track, the round limit, the root-cause rule, the rule that a pull request description does not state board or deploy status, the rule that new features after a clean automated review go in a new pull request, and the reject comment before the move.

### Next-version branches

<!-- rule:workflow-next-version-branches -->
<div class="rule-note" id="rule-workflow-next-version-branches"><a class="rule-id" href="#rule-workflow-next-version-branches">workflow-next-version-branches</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/191" title="Reason">Reason tangentswarm#191</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/prestaging.py#L24" title="Implementation">prestaging.py:24</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

<a id="next-version-branch"></a>

If a pull request does not merge cleanly into pre-staging, with main, with every pull request in Human Review, and with every pull request in Ready, the card goes to In Progress. Its worker makes the next version branch, `<branch>-vN`, where N is the next unused number. The branch starts from the merged state, so it contains what it needs from the pull request that it conflicted with. The new head goes through the loop again. If the new branch contains commits of a pull request that is still open, it is a stacked pull request (see [Stacked pull requests](#stacked-pull-requests)). Never move the branch of a card that is already in Human Review or in Ready, except to re-update a Human Review pull request against a new main after a merge, so that it stays ready to merge cleanly.

A pull request is rejected when the human or the manager agent sends it back, or closes it without a merge. A branch that is built on a rejected pull request is not valid. The next rebuild of pre-staging leaves the rejected pull request out. The worker makes a new branch from the plain branch, without the rejected work. If a Human Review card was removed, tell the human that you removed it, and why.

### Slots for agents

<!-- rule:workflow-agent-slots -->
<div class="rule-note" id="rule-workflow-agent-slots"><a class="rule-id" href="#rule-workflow-agent-slots">workflow-agent-slots</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/70" title="Reason">Reason #70</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/slots.py#L184" title="Implementation">slots.py:184</a></div>
<!-- /rule -->

Of the usual 5 to 8 running coding agents, 3 to 4 always do first implementations of Active issues. The other 2 to 3 slots are reserved for rework. See [Coding agent slots](review.md#coding-agent-slots). Finished work queues in Auto Review, and in Human Review while it waits on the human. In Progress holds first-implementation work and current rework.

### Stacked pull requests

<!-- rule:workflow-stacked-prs -->
<div class="rule-note" id="rule-workflow-stacked-prs"><a class="rule-id" href="#rule-workflow-stacked-prs">workflow-stacked-prs</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/33" title="Reason">Reason #33</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/stacked.py#L1" title="Implementation">stacked.py:1</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

A next-version branch can contain the changes of a pull request that is in Human Review or in Ready. When such a pull request goes to staging, and its head still contains the changes of another open pull request, it is a stacked pull request. Thus the new card has no conflicts to fix. Rules:

- A stacked pull request names its base in the banner. The base must be in Human Review or in Ready, or it must have merged to main. The manager agent merges the base first.
- The head of the stacked pull request contains the commits of its base, and it merges cleanly onto main plus that base. Before the coordinator installs a new tip, it saves the plain tip as `<branch>-v0`. Thus the plain content stays available.
- The pull request body of the stacked pull request starts with this banner, before all other text. Replace A with the number of the base pull request:

  ```
  # STACKED ON #A: MERGE #A INTO MAIN FIRST

  > **This pull request contains the changes of #A.** Merge it only after #A is merged into main.
  > If #A is rejected, do not merge this pull request. The coordinator resets it to its plain branch,
  > without the changes of #A, before it can be merged.
  ```

- The gate fails a stacked pull request in these conditions. The banner is missing or not at the top. Or its head contains the commits of a Human Review or Ready pull request but has no banner. Or its base was closed without a merge or went back to In Progress.

If the manager agent merges the base, the coordinator makes sure that the stacked pull request still merges cleanly onto main. If it does, the coordinator removes the banner. No other change is necessary. If it does not, the coordinator moves the stacked pull request out of Human Review or Ready to In Progress. For example, this occurs when the base was squash-merged and the stacked pull request still has the original commits of the base. The coordinator asks the worker to make the pull request again on the current main without the commits of the base. Then it goes through the normal loop again.

If the manager agent or the human rejects the base (closes it without a merge, or sends it back so that it goes back to In Progress), the stacked pull request must never merge with the changes of the base. The coordinator acts immediately, before anyone can merge the stacked pull request:

1. It moves the card of the stacked pull request out of Human Review or Ready to In Progress. This step is first, so that nobody moves the branch of a card in Human Review or Ready.
2. It resets the branch to the saved plain tip (`<branch>-v0`) and removes the banner. If there is no saved plain tip, it asks the worker to make the pull request again on main without the commits of the base.
3. It does the normal loop again on the new head. Then the pull request can take its turn at the Staging place again as an independent pull request.

The same reset applies to each pull request in Human Review that included the rejected work. Move those cards to In Progress and prepare them again, one at a time, under the lock.

## Park a worker session

<!-- rule:workflow-park-session -->
<div class="rule-note" id="rule-workflow-park-session"><a class="rule-id" href="#rule-workflow-park-session">workflow-park-session</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/219" title="Reason">Reason #219</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/parking.py#L1" title="Implementation">parking.py:1</a></div>
<!-- /rule -->

<a id="park-a-worker-session"></a>

This rule is from the maintainer, 2026-12-05, 9:24 PM ET. It builds on his rule from 9:00-9:01 PM ET the same evening: "if a Claude is idle, it should not be running. Every idle Claude should be paused." The details are in [tangentswarm #219](https://github.com/tangentcode/tangentswarm/issues/219#issuecomment-7449914224).

Parking a worker session is a swarm step. The board event starts it. This is not the Blocked column, which was formerly named Parked, and it is not the retired `parked` label. The Blocked column holds cards that wait on other tickets. This step only pauses the coding-agent session of the worker.

**When the card leaves In Progress.** When a worker's card leaves In Progress, for example to Auto Review, Needs Input, Staging, Human Review, Ready, or Done, the swarm parks that pull request's worker session at once. It records the session and the resume command. Then it closes the agent with `/exit`. The tmux window, the shell, the worktree, and the branch stay. The resume command stays at the bash prompt.

**When work returns.** The swarm resumes the parked session before it relays anything to the worker. Examples are review findings, a forwarded comment, or a message to the agent. It also resumes the session before, or when, the card moves back to In Progress.

**The idle timer is a backup.** A 5-minute idle timer can also park a session, but it is only a backup. The board event is the step that must run.

**Idle in In Progress is a stall.** A coding agent that is idle while its card is still In Progress is a stall. The stall scan nudges it, or parks it as the backup.

**Live workers and orphans.** A parked session that can be resumed counts as a live worker for stall and sanity checks. Only an In Progress pull request with no live process and no parked session is an orphan. A parked session does not count toward the Claude cap. Only a running agent process counts.

See [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit) for the `/exit` conditions, and [Coding agent slots](review.md#coding-agent-slots) for the cap.

## Live workers

<!-- rule:workflow-live-workers -->
<div class="rule-note" id="rule-workflow-live-workers"><a class="rule-id" href="#rule-workflow-live-workers">workflow-live-workers</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/30" title="Reason">Reason #30</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/stuck.py#L81" title="Implementation">stuck.py:81</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/sweep.py#L146" title="Implementation">sweep.py:146</a></div>
<!-- /rule -->

A card in In Progress must have a live worker, or a parked worker session that can be resumed. A parked session that can be resumed counts as a live worker for stall and sanity checks. Only an In Progress pull request with no live process and no parked session is an orphan. See [Park a worker session](#park-a-worker-session).

A pull request whose card has left In Progress is different: the swarm parks its worker session when the card moves. The tmux window, the shell, the saved session, the branch, and the worktree stay, so a reserved revival slot can start the agent again with feedback. Never kill the window or its processes to close an agent. A parked session does not count toward the Claude cap. See [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit).

- When a first-implementation worker finishes, the pull request moves toward Staging, and the move out of In Progress parks the worker session. The tmux window, the saved session, the branch, and the worktree stay. Then the next Active issue starts, in a new-work slot. A card that waits on a decision of the human moves to Needs Input, with the open question in a comment. There is one exception. If the human already moved the issue to Active with those questions open, the worker takes the default or recommended answer. It states the default in the pull request body. The card does not go to Needs Input for those questions. A card that waits on another ticket does not go to Needs Input. It records the native "blocked by" relationship and the `blocked` label. If it cannot be built yet, it goes to Blocked. If it is finished, it does not enter the Staging column until the blocker is in Staging, is in Human Review, is in Ready, or has merged. See [dependencies.md](dependencies.md). An issue card that has no pull request yet, and that the human did not move to Active, goes back to Triage, with the question in a comment. A pull request that returns to In Progress for rework uses a reserved revival slot. The swarm resumes the parked session before, or when, the card moves back, in its tmux window (`claude --resume <session>`, or `claude --continue`).

- A worker that ends its turn with a question about the next step is not finished. The coordinator answers the question, or sends it to the correct owner, in the same scan. It does not keep the card in In Progress without a worker.
- A resume that fails is a board event. The coordinator reads the result of the resume. If no worker started, the coordinator starts one, or moves the card out of In Progress.
- Each scan compares In Progress cards with live workers and parked sessions. A card with no live process and no parked session is an orphan, and it is a stall. A running agent that is idle while its card is still In Progress is also a stall: the scan nudges it, or parks it as a backup. The scan fixes it in the same run.

## Blocked work

<!-- rule:workflow-blocked-work -->
<div class="rule-note" id="rule-workflow-blocked-work"><a class="rule-id" href="#rule-workflow-blocked-work">workflow-blocked-work</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The full rules for dependencies are in [dependencies.md](dependencies.md). In short:

- Record each dependency as a native GitHub "blocked by" relationship, and put the `blocked` label on the issue and on its pull request. Do not write "Depends on" comments. Notes in the session of a worker do not count.
- A card that waits only on tickets that did not land goes to the Blocked column. It does not go to Backlog or Needs Input. A blocked card never starts, and the merge gates skip it. This is a start hold.
- A change that is finished but must merge after another change keeps its column. It does not enter the Staging column until the blocker is in Staging, is in Human Review, is in Ready, or has merged. Then the coordinator can prepare it as a stack on that work. This is a merge hold.
- When an item lands, the unblock step finds what it blocks and checks that every blocker of each of those items landed. A blocker that closed without landing does not count: it sends the item to Triage or Needs Input for a new plan. When every blocker landed, it removes the label, posts one comment, and moves the card from Blocked to Backlog (an issue) or to In Progress (a pull request), where the normal flow continues. A merge hold gets the final-check wake: the pull request takes its turn at the Staging place when it merges cleanly, by `git merge-tree`, with main, every Human Review pull request, and every Ready pull request.
- The periodic scan counts a card whose blockers all landed, but that is still held, as a stall, and it lifts the hold in the same run.

A change that waits on a person or on the environment does not go to Staging. Examples: a decision, missing configuration, credentials, or a service that staging does not have. Change the pull request to a draft and move the card to Needs Input. Write a comment that names what is missing and who must supply it. When the answer or the missing item arrives, the loop continues as the gate in [review.md](review.md) tells. If the human answers in a comment on the pull request or the issue, that comment is the answer: the coordinator picks it up, sends the answers, and moves the card to In Progress. A comment that is not an answer does not move the card. The human can also move the card to In Progress.

A block must point in one direction only. Sometimes a change cannot show its evidence itself. For example, it adds code that nothing on the screen uses yet. Then the screenshot must come from the follow-up change that uses the code. The follow-up must not wait for the first change to merge, because the first change cannot enter Staging without that evidence. That is a circular wait, and the two changes do not move. This case is an exception to two rules: a pull request does not usually enter the Staging column until its blocker is in Staging, is in Human Review, is in Ready, or has merged, and the staging branch usually receives only the one pull request that is being pulled. Do this:

- Start the follow-up immediately, as a separate issue. Then each change has its own Active card and its own pull request in a flow column. The branch of the follow-up starts from main, with the branch of the first change merged into it. Its pull request targets main and names the first change as its blocker.
- The preview check takes the two as one ordered pair: first the original change, then the follow-up, onto its copy of the staging branch. It deploys that pair to the preview site, takes the screenshots, and puts them in both pull request descriptions. If the check passes, both wait for the Staging place.
- Under the shared lock, the coordinator takes the two as one ordered pair: first the original change, then the follow-up, onto the current stack. It deploys that combined stack and runs the gate on both.
- If the first change cannot be demonstrated without the follow-up, both must pass the gate on that combined stack before either leaves Staging. If either fails, build the previous admitted stack in pre-staging, deploy it again, and move the failed pull request back to In Progress. The other pull request does not leave Staging in that attempt.
- If both pass, the first change goes on to Human Review or Ready, and the follow-up goes right after it, as the next item on the stack.
- On each scan, the coordinator makes sure that the blocker of each waiting card can move forward without that card. If the blocker cannot, the coordinator immediately breaks the cycle in this way.


### Blocked on the staging environment

<!-- rule:workflow-blocked-staging -->
<div class="rule-note" id="rule-workflow-blocked-staging"><a class="rule-id" href="#rule-workflow-blocked-staging">workflow-blocked-staging</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/319" title="Reason">Reason #319</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Sometimes a change is finished and reviewed, but staging itself has a fault that the worker cannot see into. For example, each file write gives a server error, but reads and other requests work, and the worker cannot read the server logs. The worker cannot take the necessary screenshots. Thus the change cannot pass the gate.

The same rules apply to a fault on a preview site. Then the change cannot pass the preview check, and when the fault is fixed, the card goes back into the loop at step 8.

- The worker stops and removes all that it made on staging. It ends its turn with a status line that says that it is blocked on staging. The line gives the symptom, the request that fails, and the causes that the worker examined and found not true.
- The coordinator counts that line as a handoff, not as a finished turn. In the same pass, it sends the symptom to the person who operates staging (the operator role, or the human if nobody else can read the server logs). The pull request changes to a draft, and the card moves to Needs Input. The comment names the staging fault and who must fix it.
- When the operator says that the fault is fixed, the coordinator tries the failed request itself. Then it tells the worker to finish the screenshots. The card goes back into the loop at step 10.
- A scan that finds a worker blocked on staging, with no message to the operator yet, counts it as a stall.

A staging fault also blocks all other changes that need screenshots on staging, and a preview fault blocks all other changes that wait for that preview site. Thus the coordinator reports the fault one time, names each change that waits on it, and continues all of them when the fault is fixed.

## Incident reports

<!-- rule:workflow-incident-reports -->
<div class="rule-note" id="rule-workflow-incident-reports"><a class="rule-id" href="#rule-workflow-incident-reports">workflow-incident-reports</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/81" title="Reason">Reason #81</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/alerts.py#L274" title="Implementation">alerts.py:274</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule is from the human, 2026-11-15, 7:08 PM ET.

Each failure of the swarm gets an incident report. The report is an issue on the board that tracks this methodology, not on the board of the product. A fix makes the failure stop. The report makes sure that the team learns why it occurred and how to prevent it.

### What is a failure

A failure is any event where the swarm did not do what this method says, or where the human had to act to make the work move again. Examples:

- A finding of the periodic sanity check, for example a card in the wrong column or two agents in one worktree.
- An agent that is hung or stuck. For example, a menu blocks it, its screen is frozen, a test process hangs, or it asks a question in its pane.
- A violation of a board rule. For example, a Done card whose head is not on main, or an issue card in a flow column with no pull request.
- An automation stall. For example, a missed handoff, Staging that does not refill, an empty Human Review while Staging holds pull requests, or an outage of the automated reviewer.
- A safety failure. For example, an agent that deleted or changed real data. See [safety.md](safety.md#incidents).

A normal review finding is not a failure. It is the loop that works. A stall that a scan finds and fixes in the same run is still a failure, and it gets a report.

### Who opens the report

- Automation opens the report when it finds the failure. The pane watcher and the periodic sanity check open the issue themselves. They fill in what happened and what they did. They mark the other sections as pending.
- When a person or an agent finds a failure that automation did not report, the coordinator opens the report.
- Open one report for each failure. If a failure occurs again with the same cause, add a comment to the open report. Do not open a second report. Automation uses a key for each failure and a limit for each hour, so a failure that repeats does not fill the board.

### Who diagnoses

The coordinator bot diagnoses each failure. It reads the logs, the events, the code, and the transcripts of the agents. It finds the root cause, with the file and the line when the cause is in code. Then it writes the Why section. The coordinator also writes the Fix section when the fix is done, and suggests the Prevention.

The coordinator does not make product choices in the Prevention section. If a prevention needs a decision from the human, write it as a question for the human, and move the card to Triage. A prevention that needs a change to the tools becomes its own issue. Name it in the Prevention section.

### The contents of a report

Each report has these four sections, in this sequence. Use the template in [adopting.md](adopting.md#4-add-the-templates).

1. **What happened.** The facts, with the times. Give the cards, the pull requests, the agents, and the log lines that show the failure.
2. **Why.** The root cause and each contributing cause. Name the code, the file, and the line when you can. Tell what you examined and found not true. If the cause is not known, say so.
3. **Fix.** What was done, by whom, and at what time. Tell how you made sure that it worked. If a part of the fix is still open, say which part.
4. **Prevention.** How to stop the same class of failure. Name each follow-up issue. Write each choice for the human as a question.

The title has the form `Incident <date> <time> ET: <what happened>`. Example: `Incident 2026-11-15 7:10 PM ET: Staging did not refill after a Human Review merge`. The first line of the body tells who opened the report and who diagnosed it, with the time.

### The card of a report

- The report goes on the board that tracks this methodology, in Backlog.
- When the Prevention section has a question for the human, the card goes to Triage, as for each issue that waits on the human.
- When the fix is done and each prevention is a named issue or a decision of the human, the coordinator closes the report.

## Deploy automation target

<!-- rule:workflow-deploy-automation -->
<div class="rule-note" id="rule-workflow-deploy-automation"><a class="rule-id" href="#rule-workflow-deploy-automation">workflow-deploy-automation</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/320" title="Reason">Reason #320</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

On 2026-11-07, the target is to replace the Actions SSH deploy jobs with a signed GitHub push webhook. This work is not finished. This section does not say that the listener operates now.

A small listener on the shared build machine verifies `X-Hub-Signature-256` with a secret that is not in git. It accepts pushes to main and to the staging branch. It sends 202 immediately and puts the existing deploy targets in a queue under the deploy lock of the machine. It records each run. A push to main deploys the production targets again after the maintainer merges. A push to the staging branch deploys the staging targets again. The manager agent may merge a Ready pull request to main. Bots still never deploy production themselves, except where a project already deploys automatically when main changes.

This stops the use of Actions minutes for deploy jobs, but not for tests. The rollout must tell where to read the deploy logs and how to send a push again. Then it must test a ping and a push that is sent again against the served commit.
