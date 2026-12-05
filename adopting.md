# Adopt this method on a new project

This guide is for a coordinator bot that sets up the method on a new repository and an empty board. Do the steps in sequence. Each step tells who does it.

## 1. Agree on the basics with the human owner

Before you set up anything, agree on these items with the human. Write the answers in the agent instructions file of the repository.

- [ ] The name of the main branch. The manager agent may merge a Final Review pull request into it. Only the human merges a Human Review pull request into it.
- [ ] Whether there is a staging environment yet. If there is no staging environment, do not do the staging steps until there is one. Say so in each pull request.
- [ ] Where worker agents run. Use a shared build machine. Never use the personal computer of the human.
- [ ] Which automated reviewer you use, how to request a review, and from which account.
- [ ] The automation that moves finished work forward operates before the first worker starts. At a minimum, it runs the pre-check, marks the pull request ready, and requests review within one hour after a worker finishes a draft with passing tests. Until that automation is available, the coordinator checks each worker by hand at least one time each hour.
- [ ] Workers end each turn with one status line that a scan can read. The line tells one of these: finished and waiting for review, waiting on the human for a named item, or continuing. A worker that waits on the human for one part tells which other parts can go to review now.
- [ ] The maximum number of review rounds. It is ten, unless the human says otherwise.
- [ ] Who the ops agent is, for root-level changes.
- [ ] Who the manager agent is for this board (product decisions, Triage, briefs, and Final Review merges).
- [ ] Which test commands are "the full suite" for each component.

Edit [team-conventions.md](team-conventions.md) so that it records the names and coding customs of this team, not those of the original team.

## 2. Set up the board

Make one board for the repository. Give it a single-select status field with these options, in this sequence:

| Column | Put a card here when | Card type |
|---|---|---|
| Inbox | The item is out of the flow for now, or it is a new ticket from a customer. Issues with the `work2` label stay here, even when they have a linked pull request | issue |
| Discuss | The issue needs careful thought or a conversation. It waits here so that simple Triage items move first | issue |
| Triage | A new issue. The manager agent triages it. It stays only when the human must decide | issue |
| Backlog | The plan is approved, but it is not in the current sprint | issue |
| Active | The issue is assigned to the swarm, it does not have the `work2` label, and it has exactly one open linked pull request in a flow column (In Progress, Auto Review, Needs Input, Ready, Staging, Final Review, or Human Review). The number of cards in Active equals the number of pull requests in those flow columns that belong to issues without the `work2` label | issue |
| In Progress | A worker works on the draft pull request now | draft pull request |
| Auto Review | The worker is finished, and the automated reviewer reviews the change | ready pull request |
| Needs Input | The latest comment is a question from a worker or the coordinator that a human must answer. A comment alone does not move the card, except when it is the human's answer to that question. When the human answers in a comment on the pull request or the issue himself, that comment is his answer. The coordinator picks it up, acts on it, and moves the card on. A comment that is not an answer does not move the card. The human can also move it to In Progress | draft pull request |
| Ready | The buffer of finished pull requests. The worker is done, the automated review is clean, and the post-check passed. A MinBot pass comment names the exact head. If a person can see the change, the preview check passed. The pull request is not on the staging environment. Finished work piles up here, because a merge is easier than a first implementation | ready pull request |
| Staging | Exists only to keep two pull requests ready for Human Review, so the human never has to wait. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging, gated and deployed to the staging environment. This column was formerly named Pending. The first eligible Staging pull request goes into Human Review when a slot opens, after only the cheap check. Pull requests headed for Final Review do not enter Staging | ready pull request |
| Final Review | The pull request comes from Ready, not through Staging, and it does not have the `human-review` label. Exactly two pull requests whenever two prepared pull requests without that label are available, and never more than two. The manager agent of the board approves it and merges it to main. It may put one on staging when it needs to check something | ready pull request |
| Human Review | The pull request was promoted from Staging, after the cheap check, and it has the `human-review` label. Exactly two pull requests whenever two prepared pull requests with that label are available, and never more than two. Only the human approves it and merges it to main | ready pull request |
| Done | The manager agent or the human merged it to main | merged pull request |
| Canceled | The pull request is closed and not merged | closed pull request |
| Parked | The draft has real work, but we decided not to merge it yet | draft pull request |

The Staging column was formerly named Pending. The board option id did not change, so no card lost its status. Tools must match the option id, not the name. See [workflow.md](workflow.md#board-columns) for the full meaning of each column.

Every board has a Triage column, including the board that tracks this methodology. New open issues go in Triage. The manager agent triages them. An issue stays there only when it needs real input from the human. A board can start with a smaller set of columns than the table above, but it must still have that Triage column. Finished pull requests that wait on the human stay in Human Review. Other finished pull requests that wait on a merge stay in Final Review. Draft pull requests that wait on an answer stay in Needs Input.

Board settings:

- [ ] Each pull request card has a Status. Use In Progress for drafts and for pull requests that still get pushes. Use Auto Review, with a review request, for all others.
- [ ] If the tracker can do it, add new issues and pull requests of the repository to the board automatically.
- [ ] When a pull request merges, move its card to Done automatically.
- [ ] When a pull request opens, give it a closing link (`Fixes`, or an equivalent). A "Part of" mention is not a closing link. Assign the issue on the Project 4 card or as the assignee (not with a `swarm` label). Copy the labels and the milestone of the issue onto the pull request. Then move the issue card to Active, or keep it there if the human already moved it to Active. Keep the two cards, unless the issue has the `work2` label. The pull request card goes through the review loop. The issue card stays in Active while it has exactly one open linked pull request in a flow column. A pull request in a flow column belongs to exactly one Active issue. If one pull request fixes more than one issue, only one of those issues is in Active, and the others stay in Backlog until the pull request merges. Do not put a second pull request for the same issue into a flow column while the first is still there. If a follow-up must run at the same time as the first change, make the follow-up a separate issue. Issues with the `work2` label stay in Inbox. Their pull requests still move through the review loop, but they do not count toward the Active total. The issue goes out of Active when it no longer has exactly one open linked pull request in a flow column.
- [ ] New issues go to Inbox or Triage. An issue without a pull request never goes in Auto Review, Ready, Staging, Final Review, or Human Review. The only time it is in Active without a pull request is the short interval after the human moves it there and before the coordinator opens the draft pull request.


## 3. Make labels

Use few labels. The maintainer expects the `fast-track` label and the `human-review` label. The `MinBot-passed` and `swarm` labels are retired. Bots must not invent labels. They may copy an inherited label, such as `fast-track` or `human-review`, from an issue onto its pull request. They must not add `MinBot-passed` or `swarm`. Swarm assignment comes from the Project 4 card or the assignee. The gate checks a MinBot pass comment on the exact head, not a label.

These labels are still in use:

| Label | Use |
|---|---|
| `approved` | The manager agent or the human approved the issue. Workers start only on approved issues. A move to Backlog by the manager agent, or a move to Active, counts as approval. |
| `work2` | The issue stays in Inbox, even when it has a linked pull request. That pull request still moves through the flow columns, but it does not count toward the Active total. |
| `parked` | The human stopped the work for now. Do not touch it until he says otherwise. |
| `blocked` | The item waits on another change or a decision. Name the blocker in a comment. |
| `ui` | The change has an effect that a person can see (UI, rendered images, or video). It needs screenshots or frames. |
| `needs-decision` | The coordinator asked the human a question and waits for the answer. |
| `follow-up` | An issue from a review finding or a neighboring case that must be a separate change. |
| `fast-track` | The maintainer moved this ticket to the front of the queues. Several tickets may carry this label, but only one runs through the fast track at a time. See [Fast track](review.md#fast-track). A pull request inherits this label from the issue that it fixes. |
| `human-review` | The maintainer marked this ticket so that its pull request goes to Human Review instead of Final Review. Only the human approves it and merges it to main. A pull request inherits this label from the issue that it fixes, the same way it inherits `fast-track`. |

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
<other change, or "nothing">

## Where to see it
<the place on staging, the steps to get there, and the staging commit that contains this head>

## Screenshot
<screenshots or frames from the preview site of the real app (never an isolated component page) for each item that a person can see, with a side-by-side view for generated media that has a reference, or "nothing visible changed">
```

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
13. **Coordinator.** Does the post-check (checklist C). If the post-check passes, the pull request moves to Ready. If a person can see the change, it first passes the preview check: the swarm deploys it on the preview site of the real app, checks the feature there, and puts the screenshots from there in the pull request. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app). Do not merge into the staging branch, deploy staging, or run the gate yet.
14. **Coordinator.** When a Human Review slot is open, when a Final Review slot is open, or when fewer than two pull requests with the `human-review` label are in Staging, runs the just-in-time cascade under the shared lock. See [The just-in-time cascade](review.md#the-just-in-time-cascade). Promotes the first eligible Staging pull request into Human Review when a Human Review slot is open. Fills an open Final Review slot from Ready and does not pre-merge that pull request into Staging. Then, while fewer than two labeled pull requests are in Staging, pulls the next clean labeled Ready pull request into Staging. Clean means it merges, by `git merge-tree`, with main, the staging branch (`work`), and every Human Review and Staging pull request. The work merge refuses on a conflict or on conflict markers. Then it deploys staging again, confirms the served `.deploy-sha`, and runs `hr-gate --apply`. Those expensive steps happen only at pull time. Never rebase or rework a pull request just to fill Staging. Every merge to main, including a Final Review merge by the manager agent, is put onto the staging server promptly, and the pull requests in Staging and in Human Review are re-updated against the new main so they stay ready to merge cleanly. If a person can see the change, makes sure that the pull request description has screenshots or frames from the preview check. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. If the lock is busy, queues a rerun. The process that holds the lock drains that rerun before it exits.
15. **Coordinator.** Checks the gate (checklist D) only during that pull step. If the gate passes, the pull request goes to Staging. If the gate fails, the pull request goes back to In Progress with the reason, and the coordinator tries the next pull request in Ready. A gate that fails only on the screenshots (condition 7a) is a wait, not a failure. See [Screenshot waits](review.md#screenshot-waits). When Final Review or Human Review has an open slot, the coordinator moves the first eligible Staging pull request into that column at once. A pull request with the `human-review` label goes to Human Review. Every other pull request goes to Final Review. That step is a card move after a cheap check only: the head did not change since the gate, the pull request still merges with main and with each Final Review and Human Review pull request, and no person commented after the gate, except comments that the coordinator cleared. The active fast-track pull request, or a high-priority one, goes first in the matching column. After a merge to main, the coordinator checks only that each Staging pull request still merges with main. It sends a merge-main relay only to the pull requests that conflict. See [Promotion from Staging](review.md#promotion-from-staging) and [After a merge to main](review.md#after-a-merge-to-main). Before a pull request enters Staging with a vN tip as its head, the coordinator installs that tip and does steps 12 to 14 again on it. The coordinator never installs a vN tip that is built on a pull request that the manager agent or the human sent back. It makes a speculative rebase only if no pull request in Ready fits the current stack, and only one at a time. If the manager agent or the human sent a Final Review or Human Review pull request back, it remakes each affected Staging pull request without the rejected work, one at a time. It tells the human in one message when a new card enters Human Review: what changed, the test counts, the staging result, and the link for the review. It does not tell the human when a card enters Final Review.
16. **Manager agent or human.** In Final Review, the manager agent approves the change and merges it to main, or sends it back. In Human Review, the human does the same.

After the first issue, record each part of the setup that did not work. Fix it before you start more workers.

## 6. Gate checklists

Do these checks on the current head each time. A new push resets them. Run the gate (checklist D) only when you pull a pull request into Staging, and only one at a time. If the shared lock is busy, the second caller queues a rerun. The process that holds the lock drains every queued rerun before it exits. Do not start a gate check on a draft pull request, or on a pull request that is still in Ready. See [The just-in-time cascade](review.md#the-just-in-time-cascade).


### A. Pre-check, before the first automated review

- [ ] The issue is approved: the manager agent moved it to Backlog, or the human decided it (with a Triage comment, a move to Active, a move to Backlog, or another approval). The issue is not parked.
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
- [ ] The targeted tests pass locally. After the pull request is ready, the Linux suites in GitHub Actions on the current head must pass before Final Review or Human Review.
- [ ] The coordinator resolves only the threads that it examined.

### C. Post-check, after the automated review is clean or at its limit

- [ ] All items in checklist A are still true.
- [ ] No P1 or P2 findings or threads are open.
- [ ] If the change touches timing, concurrency, or shared state, the related tests passed two times in sequence. Local test runs stay targeted and throttled.
- [ ] The change does not wait on another unmerged change that is not in Final Review, not in Human Review, not in Staging, and not merged. If it waits on such a change, leave it out of the Staging column and stop here. If the blocker is already in Final Review, in Human Review, or in Staging, the pull request can continue as a stack on that work.

### D. Gate at Staging entry

Check this list one time, when the pull request enters Staging. The later move into Human Review uses only the cheap check in [Promotion from Staging](review.md#promotion-from-staging). Pull requests headed for Final Review do not take this path.

- [ ] The pull request merges cleanly onto the current stack: main, the Final Review and Human Review pull requests, and the Staging pull requests ahead of it. If it conflicts with a Final Review or Human Review pull request, do not put it in Staging. Prefer the next pull request in Ready that does not conflict. If it is a stacked pull request, the body starts with the stacked banner (see [Stacked pull requests](workflow.md#stacked-pull-requests)).
- [ ] If the pull request is stacked, its base is open in Final Review, in Human Review, or in Staging, or its base merged to main. If the human sent the base back or closed it, first reset the stacked pull request (see [Stacked pull requests](workflow.md#stacked-pull-requests)). Then stop here.
- [ ] If a vN tip is the head, the coordinator checked that tip against the current stack and installed it before the card entered Staging. The tip has no commits from a pull request that the human rejected (sent back, or closed without a merge). Checklist C and the staging checks below ran on that head. Make a speculative rebase only if no pull request in Ready fits, and only one at a time.
- [ ] The pull request is not a draft.
- [ ] The pull request can merge into main.
- [ ] No P1 or P2 findings or threads are open.
- [ ] Checklist C passed on this head.
- [ ] The Linux checks in GitHub Actions are green on this exact head.
- [ ] The card is a pull request, not an issue.
- [ ] The change is merged into the staging branch and deployed. Staging is verified to serve the correct commit. The staging merge did not remove lines of the change. A pull request does not enter Staging until this is true.
- [ ] Staging can run the change, with the configuration, credentials, and services that it needs. If it cannot, do not move the card to Staging. Change the pull request to a draft and move the card to Needs Input. Write a comment that names what is missing and who must supply it (the human, or the operator who owns the environment). When it is available, mark the pull request ready, check staging again, and do this checklist again. If the head changed, go back to In Progress.
- [ ] The pull request description tells where and how to see the change.
- [ ] Each change that a person can see, such as UI, rendered images, or video, has screenshots or frames in the pull request description. They come from the preview check of the real app, not from an isolated component page. Existing screenshots count, also from an older head.

The automation that moves cards must check each item on this list.

If an item fails later, move the card back to In Progress and change the pull request to a draft.

### CI and staging setup

- Set up full Linux suites for pushes to pull requests that are ready for review, and for pushes to main. Do not run them for drafts. Cancel runs that a newer push replaces. Run Windows tests one time each week only.
- Install the shared two-slot throttle for local tests and headless browsers. Run only the test files that changed. For Vitest, use `--maxWorkers=1 --no-file-parallelism`.
- After a merge into the staging branch, check only the deployed commit, the site authentication, and a remote smoke test. Do not run full suites on the shared build machine.
- If the project has a UI, set up a preview site for each app: the same build as its staging site, from its own preview branch, with its own data and a test account for automation. A push to the preview branch deploys it, and the site shows the deployed commit. The preview check uses it before Ready. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app).

## 7. Run more than one worker

- Start one worker for each brief. Each worker has its own checkout and session.
- Look at the load and memory of the build machine before you start more workers.
- Start each worker and each test command inside the cgroup slice with limits, automatically. Apply the limit to the command inside the terminal pane, not to the terminal client.
- Keep a registry of active and parked workers. For each worker, record the issue, branch, pull request, window, worktree, saved session, last pushed head, idle time, and the resume command.
- There is no fixed maximum number of workers. When resources are low, report the memory use and limit, swap, available memory, CPU use, and load.
- Close each idle worker with `/exit`. A worker is idle when its pull request is in Auto Review, Needs Input, Ready, Staging, Final Review, or Human Review, or when it has no work. It must also be clean, have pushed all its work, and be at an empty prompt. A worker in Needs Input can have uncommitted work, because its worktree stays. Close the agent, not its terminal window. Never kill the window or its processes. An exited worker does not count toward the agent cap. Resume saved sessions in their original windows and worktrees, inside the limit. Resume them automatically when the pull request needs more work. See [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit).
- When two changes touch the same files, start the second change only after the first merges. Or leave the second change in Ready until the first change is in Staging, is in Final Review, is in Human Review, or has merged.
- Start each worker in the automatic-review mode of its agent. In that mode, a reviewer model approves routine actions, not a person. Use this mode together with the standing allow list below. Select a mode that reviews each action. Never select a mode that skips checks. Mode names change. Thus look at the current documentation of each agent. When this page was written, the modes were:
  - **Claude Code:** auto mode, `--permission-mode auto`.
  - **Codex CLI:** auto-review, `--sandbox workspace-write --ask-for-approval on-request` with `approvals_reviewer = "auto_review"`.
  - **Gemini CLI:** no reviewer mode. Start it with `--approval-mode auto_edit`, and write the allow list as allow rules in its policy settings.
  - **Another agent:** use its reviewer mode, if it has one. If it has no reviewer mode, start it with its allow list or policy settings. The short prompt check below finds the remaining prompts.

  Never start a worker in a mode that skips all checks. Examples are `--dangerously-skip-permissions` in Claude Code, `--yolo` in Codex, and the `yolo` approval mode in Gemini. The guardrails are the same in each mode: no pushes to main, to the staging branch, or to the branch of another worker. Nothing that destroys data, and nothing that touches secrets or credentials, without a question first. Write these rules as deny or ask rules in the agent settings. Then a reviewer model cannot approve them. Sometimes an agent cannot use its automatic mode, for example because the account or the model does not support it. Then it asks for permission at each prompt. The coordinator checks the mode when it starts each worker. It sets the mode if the agent started without it.
- Give each worker a standing allow list for the routine actions of its own change, for all agents: read-only commands, tests, dependency installs inside its own checkout, and commits and pushes to its own branch. Never allow pushes to main, to the staging branch, or to the branch of another worker. If a worker gets the same permission prompt on each change, the setup has a bug. Fix the allow list. Do not approve the prompt each time.
- Give each checkout its own dependency install, not a link into another checkout. Then, when you remove or install dependencies again, the change stays inside the directory of that worker.
- Look for workers that stopped at a permission prompt every 10 to 15 minutes. Do this separately from the slower stall scan. A prompt that waited for more than 10 minutes is a stall. The coordinator approves the prompt if the action stays inside the checkout and branch of the worker. If not, it asks the human.
