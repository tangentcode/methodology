# Adopt this method on a new project

This guide is for a coordinator bot that sets up the method on a new repository and an empty board. Do the steps in sequence. Each step tells who does it.

## 1. Agree on the basics with the human owner

Before you set up anything, agree on these items with the human. Write the answers in the agent instructions file of the repository.

- [ ] The name of the main branch. The manager agent merges a Ready pull request into it. For a pull request with the `human-review` label, it does so only after the human moved the card to Ready.
- [ ] Whether there is a staging environment yet. If there is no staging environment, do not do the staging steps until there is one. Say so in each pull request.
- [ ] Where worker agents run. Use a shared build machine. Never use the personal computer of the human.
- [ ] Which automated reviewer you use, how to request a review, and from which account.
- [ ] The automation that moves finished work forward operates before the first worker starts. At a minimum, it runs the pre-check, marks the pull request ready, and requests review within one hour after a worker finishes a draft with passing tests. Until that automation is available, the coordinator checks each worker by hand at least one time each hour.
- [ ] Workers end each turn with one status line that a scan can read. The line tells one of these: finished and waiting for review, waiting on the human for a named item, or continuing. A worker that waits on the human for one part tells which other parts can go to review now.
- [ ] The maximum number of review rounds. It is ten, unless the human says otherwise.
- [ ] Who the ops agent is, for root-level changes.
- [ ] Who the manager agent is for this board (product decisions, Triage, briefs, and the review and merge of Ready pull requests). Then set up its hooks, config, and scripts with [board-manager-setup.md](board-manager-setup.md).
- [ ] Which test commands are "the full suite" for each component.
- [ ] The deploy trigger. Does production deploy when a pull request merges to main, or only when the human asks? To deploy on merge, use a swarm-triggered local deploy, not a GitHub Actions deploy workflow. See [Swarm-triggered local deploys](tooling.md#swarm-triggered-local-deploys).

Edit [team-conventions.md](team-conventions.md) so that it records the names and coding customs of this team, not those of the original team.

## 2. Set up the board

Make one board for the repository. Give it a single-select status field with these options, in this sequence:

| Column | Put a card here when | Card type |
|---|---|---|
| Inbox | The item is out of the flow for now, or it is a new ticket from a customer. Issues with the `work2` label stay here, even when they have a linked pull request | issue |
| Triage | A new issue, or a ticket that is not yet worked out. The manager agent triages issues that do not have the `human-review` label. An issue with that label stays here until the human reviews the design and moves it to Backlog. An untagged issue stays only when the human must decide, or when the ticket is not yet worked out | issue |
| Discuss | The issue needs careful thought or a conversation. It waits here so that simple Triage items move first | issue |
| Backlog | The plan is approved, but it is not in the current sprint | issue |
| Active | The issue is assigned to the swarm, it does not have the `work2` label, and it has exactly one open linked pull request in a flow column (In Progress, Auto Review, Needs Input, Staging, Human Review, or Ready). The number of cards in Active equals the number of pull requests in those flow columns that belong to issues without the `work2` label. A pull request that closes several Active issues counts once for each of them. See [One pull request for several issues](workflow.md#one-pull-request-for-several-issues) | issue |
| In Progress | A worker works on the draft pull request now | draft pull request |
| Auto Review | The worker is finished, and the automated reviewer reviews the change. When the review is clean and the post-check passed, the pull request waits here for the Staging place | ready pull request |
| Staging | The Staging place: zero or one pull request. The swarm runs the tests on the head, merges the pull request into pre-staging (main plus every Human Review and Ready pull request), smoke-tests it, redeploys the staging environment, and runs the gate. This column was formerly named Pending. Then the card goes to Human Review (with the `human-review` label) or to Ready | ready pull request |
| Human Review | The issue or the pull request has the `human-review` label, so the pull request always goes here from Staging, with no exceptions, before Ready. It is already on the staging environment. There is no cap. The human tests it there and approves it by moving the card to Ready. He never presses merge. To reject it, he comments first, then moves the card to In Progress | ready pull request |
| Ready | The pull request is on the staging environment. The manager agent of the board reviews it there and merges it to main. A pull request without the `human-review` label comes here from Staging. A pull request with that label comes here when the human moves its card. At most one pull request without the label is in Staging or Ready at a time | ready pull request |
| Done | The manager agent merged it to main | merged pull request |
| Needs Input | The latest comment is a question from a worker or the coordinator that a human must answer. A comment alone does not move the card, except when it is the human's answer to that question. When the human answers in a comment on the pull request or the issue himself, that comment is his answer. The coordinator picks it up, acts on it, and moves the card on. A comment that is not an answer does not move the card. The human can also move it to In Progress | draft pull request |
| Blocked | The item waits only on other tickets that did not land yet. It has a native "blocked by" relationship and the `blocked` label. It never starts, and the merge gates skip it. This column was formerly named Parked. It is not the same as [parking a worker session](workflow.md#park-a-worker-session). See [dependencies.md](dependencies.md) | issue or draft pull request |
| Canceled | The pull request is closed and not merged | closed pull request |

The Staging column was formerly named Pending, and the Blocked column was formerly named Parked. The board option ids did not change, so no card lost its status. Tools must match the option id, not the name. See [workflow.md](workflow.md#board-columns) for the full meaning of each column.

Every board has a Triage column, including the board that tracks this methodology. New open issues go in Triage. Triage is also the holding area for tickets that are not yet worked out. Nothing enters Backlog until the ticket is right. The manager agent triages issues that do not have the `human-review` label. An issue with that label stays there until the human reviews the design and moves it to Backlog. Bots must never move it out. An untagged issue stays there when it needs real input from the human, or when it is not yet worked out. A board can start with a smaller set of columns than the table above, but it must still have that Triage column. Finished pull requests that wait on the human stay in Human Review. Other finished pull requests that wait on a merge stay in Ready. Draft pull requests that wait on an answer stay in Needs Input. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).

Board settings:

- [ ] The columns are in the order in which a card moves through the workflow, from left to right, with the side states together after Done. Check this again each time you add, rename, or remove a column, in the status field and in each board view. See [Keep the columns in progression order](workflow.md#keep-the-columns-in-progression-order).
- [ ] Each pull request card has a Status. Use In Progress for drafts and for pull requests that still get pushes. Use Auto Review, with a review request, for all others.
- [ ] If the tracker can do it, add new issues and pull requests of the repository to the board automatically.
- [ ] When a pull request merges, move its card to Done automatically.
- [ ] When a pull request opens, give it a closing link (`Fixes`, or an equivalent). A "Part of" mention is not a closing link. A Dependabot pull request needs no closing link. The author decides (`dependabot[bot]`). Every other step is the normal flow. Assign the issue on the Project 4 card or as the assignee (not with a `swarm` label). Copy the labels and the milestone of the issue onto the pull request. Then move the issue card to Active, or keep it there if the human already moved it to Active. Keep the two cards, unless the issue has the `work2` label. The pull request card goes through the review loop. The issue card stays in Active while it has exactly one open linked pull request in a flow column. A pull request in a flow column belongs to exactly one Active issue, unless it meets a condition in [One pull request for several issues](workflow.md#one-pull-request-for-several-issues). Then all of the issues that it closes are in Active, except an issue with the `work2` label, which stays in Inbox. Do not put a second pull request for the same issue into a flow column while the first is still there. If a follow-up must run at the same time as the first change, make the follow-up a separate issue. Issues with the `work2` label stay in Inbox. Their pull requests still move through the review loop, but they do not count toward the Active total. The issue goes out of Active when it no longer has exactly one open linked pull request in a flow column.
- [ ] New issues go to Inbox or Triage. An issue without a pull request never goes in Auto Review, Staging, Human Review, or Ready. The only time it is in Active without a pull request is the short interval after the human moves it there and before the coordinator opens the draft pull request.


## 3. Make labels

Use few labels. The maintainer expects the `fast-track` label and the `human-review` label. The `MinBot-passed`, `swarm`, and `tracking` labels are retired. Do not file umbrella or tracking issues: see [Umbrella and tracking issues](workflow.md#umbrella-and-tracking-issues). Bots must not invent labels. They may copy an inherited label, such as `fast-track` or `human-review`, from an issue onto its pull request. They must not add `MinBot-passed` or `swarm`. Swarm assignment comes from the Project 4 card or the assignee. The gate checks a MinBot pass comment on the exact head, not a label.

These labels are still in use:

| Label | Use |
|---|---|
| `approved` | The manager agent or the human approved the issue. Workers start only on approved issues. A move to Backlog by the manager agent, or a move to Active, counts as approval. |
| `work2` | The issue stays in Inbox, even when it has a linked pull request. That pull request still moves through the flow columns, but it does not count toward the Active total. |
| `blocked` | The item waits on another ticket that did not land. Also set the native "blocked by" relationship to each blocker. The relationship is the source of truth. Put the label on the issue and on its pull request. An item that waits on a decision goes to Triage or Needs Input instead. See [dependencies.md](dependencies.md). |
| `ui` | The change has an effect that a person can see (UI, rendered images, or video). It needs screenshots or frames. |
| `needs-decision` | The coordinator asked the human a question and waits for the answer. |
| `follow-up` | An issue from a review finding or a neighboring case that must be a separate change. |
| `fast-track` | The maintainer moved this ticket to the front of the queues. Several tickets may carry this label, but only one runs through the fast track at a time. See [Fast track](review.md#fast-track). A pull request inherits this label from the issue that it fixes. |
| `human-review` | The maintainer marked this ticket for two human checkpoints. In Triage, the issue stays until the human reviews the design and moves it to Backlog. The human may also remove the label then. After Staging, a pull request that still has the label goes to Human Review, and only the human approves it, by moving its card to Ready. Then the manager agent merges it. Bots must never move a `human-review` issue out of Triage. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints). The maintainer decides the tag. Normally the manager agent of the board adds it to the issue at triage time, either because the maintainer told it to or, for a large pile of tickets, because the maintainer asked it to decide for itself. If it adds the label, it leaves the issue in Triage for the design review. The tools then copy it from the issue onto the pull request, like `fast-track`. Most tickets do not have it, and those go through staging straight to Ready. A pull request inherits this label from the issue that it fixes, the same way it inherits `fast-track`. |

Review priorities (P1, P2) come from the findings of the automated reviewer. Do not also make labels for them.

## 4. Add the templates

Add an issue template to the repository:

```markdown
## Goal
<one or two sentences: what changes for the user>

## Mockup
<A picture or sketch of how the change should look or work, whenever that is possible. Usual form: a PNG of the wanted UI (or today versus wanted), or a mermaid diagram or text sketch, with alt text, and a short caption that starts "Mockup, not staging." If a mockup is not possible, say why. See [Triage](workflow.md#triage).>

## Code context and cause
<the related component, files, or modules, and why the problem occurs>

## Fix options
1. <option>
2. <option>
<two to four numbered options, with a recommendation that the maintainer can select in one comment>

## Approach
<the design that the maintainer selected>

## Choices of the human owner
- <choice>

## Out of scope
- <item that is not in this change>

## Tests
- <case>

## Acceptance
<how the human will check it, usually on staging>
```

Add a pull request template:

```markdown
Fixes <issue reference>   (or: Part of <issue reference>, when this pull request is only a part of the issue)

## What changed
<summary>

## Approach
<why this design, and which existing mechanism it uses again>

## Root-cause fixes
For each review finding: the root cause, the neighboring cases, and the tests.
- <finding>: <root cause>. Cases: <list>. Tests: <names>.

## Tests
<command>: <passed>/<total>

## Blocked on
<other change, also set as a native "blocked by" relationship, or "nothing">

## Where to see it
<the place on staging, the steps to get there, and the staging commit that contains this head>

## Screenshot
<screenshots or frames from the preview site of the real app (never an isolated component page) for each item that a person can see, with a side-by-side view for generated media that has a reference, or "nothing visible changed">
```

An agent with no browser attaches each screenshot as [Attach an image with no browser](tooling.md#attach-an-image-with-no-browser) tells. The gate accepts only the two URL forms on that page.

Add an incident report template to the repository of the board that tracks this method. Each failure of the swarm gets one report. See [Incident reports](workflow.md#incident-reports). The title has the form `Incident <date> <time> ET: <what happened>`.

```markdown
Incident report. Opened by <automation or agent>, <date> <time> ET. Diagnosed by <coordinator>, <date> <time> ET. Related: <issues and pull requests>.

## What happened
<the facts, with the times: the cards, pull requests, agents, and log lines that show the failure>

## Why
1. <the root cause, with the code, file, and line when you can>
2. <each contributing cause>
<what you examined and found not true; or "Not known" and what is still to examine>

## Fix
- <time>: <what was done, by whom, and how you made sure that it worked>
- Still open: <the part of the fix that is not done, or "nothing">

## Prevention
- <how to stop the same class of failure, with the follow-up issue that does it>
- <each choice for the human, as a question>
```

Title rules: a feature request title says what the thing should do (example: "PTW mouse back button should undo the last annotation while dictating"). A plain present-tense title (example: "... undoes ...") is a bug report. Do not write a feature request as a present-tense statement. Each issue has a GitHub issue type: Feature, Bug, or Task. The pull request that implements a feature is titled as an imperative (example: "Make the back button undo the last annotation while dictating"). It completes the sentence "Merging this pull request will ...". See [working-agreements.md](working-agreements.md#issue-and-pull-request-titles).

A title must read as a plain sentence. Keep the articles. Quote each literal word that the title discusses. A reader must be able to parse the title without reading the body.

Copy the brief template from [briefs.md](briefs.md) into the notes of the manager agent. Briefs do not go in the repository. The coordinator keeps a copy when it starts the worker.

Add a short agent instructions file at the root of the repository. Put these rules in it: the root-cause rule, the branch rules, and the rule that workers do not merge, deploy, or resolve review threads. Open this file as the first pull request (step 5). Then the human approves the rules in the same way as code.

## 5. Do the first issue

Use a small, real issue for the first run. Then problems with the setup show early.

1. **Human or tracker.** Puts the issue in Triage.
2. **Manager agent.** Writes options in a comment. **Human.** Decides in a comment, or by a move of the issue to Active or to Backlog. Edits to the comment also count. The coordinator sends that comment to the manager agent. A move to Active, with no comment, is sufficient approval to start the worker.
3. **Manager agent.** Writes the brief from the template, with each choice from the comment of the human, or with the default or recommended answers if the human moved the issue to Active with no comment. Moves the card to Backlog, unless the human already moved it to Active. Or it writes questions on the issue and keeps the issue in Triage, unless the human already moved it to Active.
4. **Coordinator.** Makes a checkout for the worker on the build machine. Starts the worker in its own terminal session and sends the brief. If the human moved the issue to Active, start the worker even when questions are still open.
5. **Worker.** Makes the branch from the latest main, makes a first commit, pushes the branch, and stops. The worker does not open the pull request. If it takes a default or recommended answer, it will state that default in the pull request body.
6. **Coordinator.** Opens a draft pull request from that branch against main, with a closing link. Assigns the issue on the Project 4 card or as the assignee. Copies the labels and the milestone of the issue onto the pull request. Does not add a `swarm` label. Moves the issue card to Active, or keeps it there, and moves the pull request card to In Progress. After the pull request is open, the issue is never in Active without that link. A "Part of" mention is not a closing link. Then the coordinator tells the worker to continue.
7. **Worker.** Writes code and tests. Runs locally only the targeted test files, through the shared two-slot throttle, with one test worker process. Pushes, and reports the head commit and the number of tests that pass.
8. **Coordinator.** Does the pre-check (checklist A below).
9. **Coordinator.** Marks the pull request ready, moves the card to Auto Review, and requests round 1 of the automated review.
10. **Coordinator.** Reads the findings. For each P1 or P2, it changes the pull request to a draft, moves the card to In Progress, and sends the finding to the worker with the root-cause rule.
11. **Worker.** Fixes the root cause, tests the neighboring cases, updates the pull request body, pushes, and reports.
12. **Coordinator.** Makes sure of each fix on the new head (checklist B) and resolves the threads. Then it starts again from step 9 until a round is clean. After 10 rounds without a clean pass, it moves the pull request to Needs Input instead of requesting another review. See [Round limit](review.md#round-limit).
13. **Coordinator.** Does the post-check (checklist C). If the post-check passes, the pull request waits in Auto Review for the Staging place. If a person can see the change, it first passes the preview check: the swarm deploys it on the preview site of the real app, checks the feature there, and puts the screenshots from there in the pull request. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app). Do not merge into the staging branch, deploy staging, or run the gate yet.
14. **Coordinator.** When the Staging place is free, or when main moved, runs the cascade under the shared lock. See [The cascade](review.md#the-cascade). Takes the next clean pull request in the queue of Auto Review into Staging, one at a time. A pull request without the `human-review` label goes in only when no other such pull request is in Staging or Ready. Clean means it merges, by `git merge-tree`, with main, every Human Review pull request, and every Ready pull request. In the Staging place it runs the tests on the head, merges the pull request into pre-staging, runs the smoke test, redeploys staging fast, confirms the served `.deploy-sha`, and runs `hr-gate --apply`. Those expensive steps happen only here. Never rebase or rework a pull request just to fill the Staging place. Every merge to main is put onto the staging server promptly, and the pull requests in Human Review are re-updated against the new main so they stay ready to merge cleanly. If a person can see the change, makes sure that the pull request description has screenshots or frames from the preview check. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet.
15. **Coordinator.** Checks the gate (checklist D) only in the Staging place. If the gate passes, the card goes to Human Review (with the `human-review` label) or to Ready, as a card move. If the gate fails, the pull request goes back to In Progress with the reason, and the coordinator takes the next pull request in the queue. A gate that fails only on the screenshots (condition 7a) is a wait, not a failure. See [Screenshot waits](review.md#screenshot-waits). If a pull request does not merge cleanly into pre-staging, its worker makes the next version branch. See [Next-version branches](workflow.md#next-version-branches). After a merge to main, the coordinator checks only that each Human Review pull request still merges with main. It sends a merge-main relay only to the pull requests that conflict. See [After a merge to main](review.md#after-a-merge-to-main).
16. **Manager agent or human.** In Ready, the manager agent reviews the change on staging and merges it to main right away, or sends it back. In Human Review, the human tests the change on staging and approves it by moving the card to Ready, or rejects it with a comment and a move to In Progress. He does not merge.

After the first issue, record each part of the setup that did not work. Fix it before you start more workers.

## 6. Gate checklists

Do these checks on the current head each time. A new push resets them. Run the gate (checklist D) only in the Staging place, and only one pull request at a time. If the shared lock is busy, the second caller queues a rerun. The process that holds the lock drains every queued rerun before it exits. Do not start a gate check on a draft pull request, or on a pull request that still waits in Auto Review. See [The cascade](review.md#the-cascade).


### A. Pre-check, before the first automated review

- [ ] The issue is approved: the manager agent moved it to Backlog, or the human decided it (with a Triage comment, a move to Active, a move to Backlog, or another approval). Every native blocker of the issue landed, or the change is finished and waits only in a merge hold. See [Start holds and merge holds](dependencies.md#start-holds-and-merge-holds).
- [ ] The branch starts from main, and the base of the pull request is main.
- [ ] The change does what the issue and the brief asked, and nothing more.
- [ ] The change obeys each choice in the brief.
- [ ] There are tests for the cases in the brief.
- [ ] The targeted local tests pass, and the counts agree with the report of the worker. Full Linux suites run in GitHub Actions, not on the shared build machine.
- [ ] There are no secrets, credentials, or machine-specific paths in the commits.
- [ ] The pull request can merge into main.

### B. After each fix push

- [ ] Each finding that the coordinator sent is fixed on the new head.
- [ ] The fix is for the root cause, not only for the reported line.
- [ ] The pull request body gives the neighboring cases, and each case has a test.
- [ ] The targeted tests pass locally. After the pull request is ready, the Linux suites in GitHub Actions on the current head must pass before the pull request leaves Staging.
- [ ] The coordinator resolves only the threads that it examined.

### C. Post-check, after the automated review is clean or at its limit

- [ ] All items in checklist A are still true.
- [ ] No P1 or P2 findings or threads are open.
- [ ] If the change touches timing, concurrency, or shared state, the related tests passed two times in sequence. Local test runs stay targeted and throttled.
- [ ] The change does not wait on another unmerged change that is not in Staging, not in Human Review, not in Ready, and not merged. If it waits on such a change, leave it out of the Staging column and stop here. If the blocker is already in Staging, in Human Review, or in Ready, the pull request can continue as a stack on that work.

### D. Gate at Staging entry

Check this list one time, in the Staging place. The card then moves to Human Review or to Ready with no second full gate.

- [ ] The pull request merges cleanly into pre-staging: main plus every Human Review and Ready pull request. If it conflicts with main or with a Human Review pull request, it does not pass, and its worker makes the next version branch. If it is a stacked pull request, the body starts with the stacked banner (see [Stacked pull requests](workflow.md#stacked-pull-requests)).
- [ ] If the pull request is stacked, its base is open in Human Review or in Ready, or its base merged to main. If the human sent the base back or closed it, first reset the stacked pull request (see [Stacked pull requests](workflow.md#stacked-pull-requests)). Then stop here.
- [ ] If a next-version branch (`<branch>-vN`) is the head, the swarm merged it into pre-staging as the first step of this checklist. It has no commits from a pull request that the human rejected (sent back, or closed without a merge). Checklist C and the staging checks below ran on that head.
- [ ] The pull request is not a draft.
- [ ] The pull request can merge into main.
- [ ] No P1 or P2 findings or threads are open.
- [ ] Checklist C passed on this head.
- [ ] The Linux checks in GitHub Actions are green on this exact head.
- [ ] The card is a pull request, not an issue.
- [ ] The merged result passed the smoke test in pre-staging, and staging was redeployed from it and verified to serve the correct commit. The merge did not remove lines of the change. A card does not leave Staging until this is true.
- [ ] Staging can run the change, with the configuration, credentials, and services that it needs. If it cannot, do not let the card leave Staging for Human Review or Ready. Change the pull request to a draft and move the card to Needs Input. Write a comment that names what is missing and who must supply it (the human, or the operator who owns the environment). When it is available, mark the pull request ready, check staging again, and do this checklist again. If the head changed, go back to In Progress.
- [ ] The pull request description tells where and how to see the change.
- [ ] Each change that a person can see, such as UI, rendered images, or video, has screenshots or frames in the pull request description. They come from the preview check of the real app, not from an isolated component page. Existing screenshots count, also from an older head.

The automation that moves cards must check each item on this list.

If an item fails later, move the card back to In Progress and change the pull request to a draft.

### CI and staging setup

- Set up full Linux suites for pushes to pull requests that are ready for review, and for pushes to main. Do not run them for drafts. Cancel runs that a newer push replaces. Run Windows tests one time each week only.
- Install the shared two-slot throttle for local tests and headless browsers. Run only the test files that changed. For Vitest, use `--maxWorkers=1 --no-file-parallelism`.
- After a merge into the staging branch, check only the deployed commit, the site authentication, and a remote smoke test. Do not run full suites on the shared build machine.
- If the project has a UI, set up a preview site for each app: the same build as its staging site, from its own preview branch, with its own data and a test account for automation. A push to the preview branch deploys it, and the site shows the deployed commit. The preview check uses it before the Staging place. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app).

## 7. Run more than one worker

- Start one worker for each brief. Each worker has its own checkout and session.
- Look at the load and memory of the build machine before you start more workers.
- Start each worker and each test command inside the cgroup slice with limits, automatically. Apply the limit to the command inside the terminal pane, not to the terminal client.
- Keep a registry of active and parked workers. For each worker, record the issue, branch, pull request, window, worktree, saved session, last pushed head, idle time, and the resume command.
- There is no fixed maximum number of workers. When resources are low, report the memory use and limit, swap, available memory, CPU use, and load.
- Park each worker session when its card leaves In Progress, and close each idle worker with `/exit`. A worker is idle when its pull request is in Auto Review, Needs Input, Staging, Human Review, or Ready, or when it has no work. It must also be clean, have pushed all its work, and be at an empty prompt. A worker in Needs Input can have uncommitted work, because its worktree stays. Close the agent, not its terminal window. Never kill the window or its processes. The board event is the step that parks the session. A 5-minute idle timer is only a backup. A parked session does not count toward the agent cap. For stall and sanity checks, a parked session that can be resumed counts as a live worker. Resume saved sessions in their original windows and worktrees, inside the limit, before any relay and before or when the card moves back to In Progress. See [Park a worker session](workflow.md#park-a-worker-session) and [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit).
- When two changes touch the same files, start the second change only after the first merges. Or leave the second change in Auto Review until the first change is in Staging, is in Human Review, is in Ready, or has merged.
- Start each worker in the automatic-review mode of its agent. In that mode, a reviewer model approves routine actions, not a person. Use this mode together with the standing allow list below. Select a mode that reviews each action. Never select a mode that skips checks. Mode names change. Thus look at the current documentation of each agent. When this page was written, the modes were:
  - **Claude Code:** auto mode, `--permission-mode auto`.
  - **Codex CLI:** auto-review, `--sandbox workspace-write --ask-for-approval on-request` with `approvals_reviewer = "auto_review"`.
  - **Gemini CLI:** no reviewer mode. Start it with `--approval-mode auto_edit`, and write the allow list as allow rules in its policy settings.
  - **Another agent:** use its reviewer mode, if it has one. If it has no reviewer mode, start it with its allow list or policy settings. The short prompt check below finds the remaining prompts.

  Never start a worker in a mode that skips all checks. Examples are `--dangerously-skip-permissions` in Claude Code, `--yolo` in Codex, and the `yolo` approval mode in Gemini. The guardrails are the same in each mode: no pushes to main, to the staging branch, or to the branch of another worker. Nothing that destroys data, and nothing that touches secrets or credentials, without a question first. Write these rules as deny or ask rules in the agent settings. Then a reviewer model cannot approve them. Sometimes an agent cannot use its automatic mode, for example because the account or the model does not support it. Then it asks for permission at each prompt. The coordinator checks the mode when it starts each worker. It sets the mode if the agent started without it.
- Give each worker a standing allow list for the routine actions of its own change, for all agents: read-only commands, tests, dependency installs inside its own checkout, and commits and pushes to its own branch. Never allow pushes to main, to the staging branch, or to the branch of another worker. If a worker gets the same permission prompt on each change, the setup has a bug. Fix the allow list. Do not approve the prompt each time.
- Give each checkout its own dependency install, not a link into another checkout. Then, when you remove or install dependencies again, the change stays inside the directory of that worker.
- Look for workers that stopped at a permission prompt every 10 to 15 minutes. Do this separately from the slower stall scan. A prompt that waited for more than 10 minutes is a stall. The coordinator approves the prompt if the action stays inside the checkout and branch of the worker. If not, it asks the human.
