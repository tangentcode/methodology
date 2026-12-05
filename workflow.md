# Workflow

## Artifacts

- **Issue.** Gives one goal, the approach, and the acceptance criteria. Work starts as an issue in Triage. The human decides what to build in a comment on that issue, or by a move of the issue to Active or to Backlog. A feature request title says what the thing should do, and uses "should". A plain present-tense title is a bug report. Each issue has a type: Feature, Bug, or Task. See [working-agreements.md](working-agreements.md). When that is possible, the issue includes a mockup of how the change should look or work. See [Triage](#triage).
- **Brief.** The instructions of the manager agent to one worker for one change. A change is a full issue or a named part of one. See [briefs.md](briefs.md).
- **Pull request.** One for each change of a worker. Its branch starts from main, and it targets main. It starts as a draft. An issue usually becomes one pull request. But you can divide a large issue into many pull requests. Each one has its own worker and branch, and each one names the part of the issue that it covers. Only one of those pull requests is in a flow column at a time. If a follow-up must run at the same time as the first change, for example to supply evidence, make the follow-up a separate issue. A partial pull request refers to the issue without a closing keyword, for example `Part of #N`. Only the pull request that completes the acceptance criteria of the issue uses a closing keyword, such as `Fixes #N`. Thus a merge of a partial change does not close the issue too early. The title completes the sentence "Merging this pull request will ..." and starts with a verb in the imperative.
- **Board.** One card for each issue or pull request. The column tells what occurs next.
- **Staging branch.** An integration branch that collects changes for tests on the staging environment. It is never merged into main.
- **Incident report.** An issue on the board of the methodology that records one failure of the swarm: what happened, why, the fix, and the prevention. See [Incident reports](#incident-reports).

## Milestones and labels

A pull request inherits the labels and the milestone of every issue that it fixes. Then a board filter can show the issues and the pull requests together, and the maintainer can find the pull request on the board.

This rule is from 2026-11-14, 7:21 PM ET, with a label decision at 7:22-7:23 PM ET.

- When you open a pull request for an issue, copy the milestone and the labels of that issue onto the pull request.
- When an issue gets a milestone or a label, or those change, while a pull request for it is open, copy the new milestone and labels onto the pull request.
- If one pull request fixes issues with different milestones, use the milestone with the earliest deadline.
- If one pull request fixes more than one issue, it receives every inherited label from each of those issues. Only one of those issues is in Active. The others stay in Backlog until the pull request merges.
- The swarm tools copy the labels and the milestone when the pull request opens, and again when the issue or the pull request is edited. A sweep backfills existing pull requests that are missing them.

The maintainer expects the `fast-track` label and the `human-review` label. The `MinBot-passed` and `swarm` labels are retired. Bots must not invent labels. They may copy an inherited label, such as `fast-track` or `human-review`, from an issue onto its pull request. They must not add `MinBot-passed` or `swarm`. Swarm assignment comes from the Project 4 card or the assignee, not from a label. A state is a column, not a label: there is no `run-ci` label, because whether a pull request is in its test run is shown by the CI column. The gate checks a MinBot pass comment on the exact head, not a `MinBot-passed` label. See [The gate at Staging entry](review.md#the-gate-at-staging-entry).

## Board columns

| Column | Holds | Who moves the card in |
|---|---|---|
| Inbox | Items that are out of the flow for now. After launch, new tickets from customers. A sandboxed agent reviews each ticket, does the steps to see the problem (if there is a problem), and suggests what to do. Issues with the `work2` label stay here, even when they have a linked pull request | All |
| Discuss | Issues that need careful thought or a conversation. They wait here so that simple Triage items move first | Human |
| Triage | Open issues only. The manager agent of the board reviews each new one, usually the same day, and moves it to Backlog, merges it into a duplicate, or closes it. An issue stays here only when it needs real input from the human: a decision about product direction, spending money, or a security trade-off. That issue carries a one-line question for the human | Coordinator (in), manager agent (out) |
| Backlog | Open issues only. Each one has an approved plan, but it is not in the current sprint. Workers can take these lower-priority issues when they have time | Human or coordinator |
| Active | Open issues only. Each one is assigned to the swarm, does not have the `work2` label, and has exactly one open linked pull request in a flow column (In Progress, Auto Review, CI, Needs Input, Ready, Staging, Final Review, or Human Review). The number of cards in Active equals the number of pull requests in those flow columns that belong to issues without the `work2` label | Coordinator |
| In Progress | Draft pull requests for active issues. A worker works on each one now | Coordinator |
| Auto Review | Pull requests that are marked ready. The worker is finished, and the automated, adversarial reviewer runs. A change that a person can see stays here during the preview check, after the post-check and before Ready | Coordinator |
| CI | Pull requests that the automated review cleared and that passed the other checks of the coordinator on the current head. Only the tests are missing. The column holds zero or one pull request, never two. While the tests run, the card waits here. A board whose repos have no tests for the swarm to start has no CI column. See [The CI column](#the-ci-column) | Coordinator, from Auto Review |
| Needs Input | Draft pull requests where the worker needs more information. The latest comment is a question from the worker or the coordinator that a human must answer. Examples: a missing decision, configuration, credential, or service. A comment alone does not move the card, except when it is the human's answer to that question. When the human answers that question in a comment on the pull request or the issue himself, that comment is his answer. The coordinator picks it up, acts on it, and moves the card on. It does not ask the same question again in chat, and it does not leave the card stuck. A comment that is not an answer does not move the card. The human can also move the card out | Coordinator (in), coordinator or human (out) |
| Ready | The buffer of finished pull requests. The worker is done, the automated review is clean, the post-check of the coordinator passed, and the tests are green on the exact head (the CI column, when the board has it). A MinBot pass comment names the exact head. If a person can see the change, the preview check passed, and its screenshots are in the pull request. The pull request is not merged into the staging branch, not deployed, and not gated. The one exception is a pull in a [screenshot wait](review.md#screenshot-waits). Finished work piles up here, because a merge is easier than a first implementation. See [Just-in-time review](#just-in-time-review) and [Coding agent slots](review.md#coding-agent-slots) | Coordinator |
| Staging | Exists only to keep two pull requests ready for Human Review, so the human never has to wait. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging. This column was formerly named Pending. Each Staging pull request is already gated and deployed to the staging environment. The first eligible Staging pull request goes into Human Review immediately when a slot opens, as a card move after only the cheap check. Pull requests headed for Final Review do not enter Staging and are not pre-merged into the staging branch | Coordinator |
| Final Review | Finished pull requests that do not have the `human-review` label. They wait on the manager agent of the board to approve them and merge them to main. They come from Ready, not through Staging. Exactly two pull requests whenever two prepared pull requests without that label are available, and never more than two. The two must never conflict with each other, with main, or with a pull request in Human Review. The manager agent may put one on staging when it needs to check something, then merges it itself. See [Just-in-time review](#just-in-time-review) | Coordinator, from Ready |
| Human Review | Finished pull requests that were promoted from Staging and have the `human-review` label. They wait on the human to test and merge them to main. Exactly two pull requests whenever two prepared pull requests with that label are available, and never more than two. The two must never conflict with each other, with main, or with a pull request in Final Review. See [Just-in-time review](#just-in-time-review) | Coordinator, from Staging |
| Done | Pull requests that are merged to main | The manager agent, the human, or the board on merge |
| Canceled | Closed pull requests that will not merge. This is an error state: work started that must not have started | Human or coordinator |
| Parked | Draft pull requests with real work that we decided not to merge into main or staging yet. This column is usually empty | Human or coordinator |

The Staging column was formerly named Pending. The board option id did not change, so no card lost its status. Tools must match the option id, not the name.

A board can start with a smaller set of columns than this table. It must still have a Triage column. New open issues go in that column. The manager agent triages them, and an issue stays there only when it needs real input from the human. This is true on every board, including the board that tracks this methodology. Finished pull requests that wait on the human stay in Human Review. Other finished pull requests that wait on a merge stay in Final Review. Draft pull requests that wait on an answer stay in Needs Input.

The staging server must always reflect current main plus the pull requests in Staging and in Human Review, and the pulls in a [screenshot wait](review.md#screenshot-waits). Every merge to main, including a Final Review merge by the manager agent, must get onto the staging server promptly. After each of those merges, the pull requests in Staging and in Human Review are re-updated against the new main so they stay ready to merge cleanly. Pull requests headed for Final Review are not pre-merged into the staging branch. The manager agent may put one there when it needs to check something. Final Review holds exactly two pull requests whenever two prepared pull requests without the `human-review` label are available, and those pull requests come from Ready. Human Review holds exactly two pull requests whenever two prepared pull requests with that label are available, and those pull requests come from Staging. The two columns have separate slots. Staging exists only to keep two pull requests ready for Human Review, so the human never has to wait. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging. The expensive steps happen only at pull time. When a pull request enters Staging, its merge into the staging branch is the dry run for its merge into main. Do these merges in order, one at a time.

When you move a card to Auto Review, also mark the pull request ready. When you move a card back to In Progress or Needs Input, also change the pull request to a draft.

A comment alone does not move a ticket, except when it is the human's answer to an open question. When the human answers an open question, for example one in Needs Input, by commenting on the pull request or the issue himself, that comment is his answer. The coordinator must pick it up, act on it, and move the card on. It must not ask the same question again in chat, and it must not leave the card stuck. A comment that is not an answer does not move the card.

A comment from the human on a pull request in Human Review does not move the card. The human can come back later and add more comments. Only a column move by the human starts the next step from Human Review:

- Human Review to In Progress means that the human rejected the change. The coordinator sends the comments of the human to the worker, and the loop goes back to the fix step.

- Final Review to In Progress means that the manager agent sent the change back. The coordinator sends the comments to the worker, and the loop goes back to the fix step.

- Needs Input to In Progress means that the questions are answered. The coordinator sends the answers to the worker, and the worker continues the work. The coordinator makes this move when the human's comment is the answer, or when the human moves the card.

Automation must act directly on these column-move events.

Discuss is a side column. It is not a step in the loop. It holds issues that need careful thought or a conversation. They wait here so that simple Triage items move first. The coordinator does not start a worker for a Discuss item. It does not count a Discuss item as waiting on the human. The human writes comments on the issue. The agent then writes the issue body again to agree with the answers. This continues until the issue is ready for Backlog or Active. Agents do not move the card forward themselves. On a board that also has Inbox and Triage, Discuss is after Inbox and before Triage.

### Issues and pull requests on the board

Each pull request card must have a Status. Set a new card to In Progress if the pull request is a draft or still gets pushes. If not, set it to Auto Review and request a review. Never leave the Status empty.

Issues and pull requests use different columns. Issues go in Inbox, Discuss, Triage, Backlog, and Active. Pull requests go in all the columns from In Progress to Parked. Do not remove an issue card when a pull request links it. If the issue does not have the `work2` label, it moves to Active and stays there while that pull request is open in a flow column. Issues with the `work2` label stay in Inbox, even when they have a linked pull request. The pull request of a `work2` issue still moves through the flow columns in the usual way. It does not move the issue out of Inbox, and it does not count toward the Active total. When the manager agent or the human merges a pull request of an Active issue, close the issue, move it out of Active, and delete the branch. When the manager agent or the human merges a pull request of a `work2` issue, close the issue in Inbox and delete the branch. When the blocker of a waiting pull request merges, the coordinator updates the pull request. That pull request can then move to Ready, or be pulled into Staging when it merges cleanly, by `git merge-tree`, with main, the staging branch (`work`), and every Final Review, Human Review, and Staging pull request.


The manager agent approves an issue by a move of the issue to Backlog. The human can also approve an issue in a Triage comment, or by a move of the issue to Active or to Backlog. A move to Active, with no comment, is sufficient approval to start the worker. A move to Backlog approves the plan, but does not start the worker yet.

When the coordinator starts a worker, the worker pushes a first commit on its branch. Then the coordinator assigns the issue on the Project 4 card or as the assignee, and opens a draft pull request from that branch, with a closing link such as `Fixes`. It copies the labels and the milestone of the issue onto the pull request. It does not add a `swarm` label. Then the issue card stays in Active, or moves to Active, and the worker continues. After the pull request is open, the issue is never in Active without that link. A "Part of" mention is not a closing link.


If the issue has open questions when the human moves it to Active, the worker takes the default or recommended answer and builds it. It does not ask the human again for those questions. It states which default it took in the pull request body. The card does not go to Needs Input for those questions.

Active holds only open issues that are assigned to the swarm, that do not have the `work2` label, and that have exactly one open linked pull request in a flow column (In Progress, Auto Review, CI, Needs Input, Ready, Staging, Final Review, or Human Review). The number of cards in Active equals the number of pull requests in those flow columns that belong to issues without the `work2` label. A pull request of a `work2` issue still moves through the flow columns, but it does not have an Active issue card and it does not count in that total. A pull request in a flow column belongs to exactly one Active issue. If one pull request fixes more than one issue, only one of those issues is in Active, and the others stay in Backlog until the pull request merges. An Active issue has only one pull request in a flow column at a time. If a follow-up must run at the same time as the first change, make the follow-up a separate issue. The pull request card of an Active issue moves through the flow columns. Do not move the issue card through those columns. Do not remove the issue from the board while that linked pull request is open.

When the issue no longer has exactly one open linked pull request in a flow column, it goes out of Active. If a pull request used `Fixes` (or an equivalent closing phrase) and GitHub closed the issue, the issue card goes to Done. If the issue is still open, it goes back to Triage or Backlog, as necessary.

An issue without a pull request never goes in Auto Review, CI, Ready, Staging, Final Review, or Human Review. The only time it is in Active without a pull request is the short interval after the human moves it there and before the coordinator opens the draft pull request. If an issue waits on the human and is not in Active, write a question on it and put it in Triage. Do not move it into a pull-request column. An issue in Discuss stays in Discuss. Parked items stay parked. Issues with the `work2` label stay in Inbox.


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
    AR -->|clean, post-check passes, the CI place is free| CI[CI]
    CI -->|tests green on the head| R[Ready]
    CI -->|tests red| IP
    CI -->|head changed| AR
    R -->|pulled, merge, deploy, gate passes| P[Staging]
    P -->|Final Review slot opens, no human-review label| FR[Final Review]
    P -->|Human Review slot opens, human-review label| HR[Human Review]
    FR -->|manager agent moves the card, or a late finding| IP
    FR -->|stacked PR whose base was rejected: reset to plain branch| IP
    FR -->|manager agent merges to main| D[Done]
    HR -->|human moves the card to In Progress, or a late finding| IP
    HR -->|stacked PR whose base was rejected: reset to plain branch| IP
    HR -->|human merges to main| D
```

The issue card stays in Active while its pull request is open in a flow column. The pull request card moves through In Progress, Auto Review, CI, Needs Input, Ready, Staging, Final Review, and Human Review.


### The CI column

This rule is from 2026-12-04, 7:19 PM ET. The maintainer said that the test run is a state, so it is a column and not a label: "it's a state. It's not a label. It's a state. It should be a column. And there should be one thing in it, or zero or one things in it." It replaces the `run-ci` label of platform #661. He confirmed it at 8:11 PM ET the same day: "Yes, merge the CI column rules and start building it."

The CI column sits between Auto Review and Ready. It holds zero or one pull request. A board whose repos have no tests for the swarm to start does not have the column, and its pull requests go from Auto Review straight to Ready.

- **Entry.** Only from Auto Review. Everything that the coordinator checks before Ready must already be true on the current head: not a draft, no open question, no conflict with main, and a clean automated review with no open thread. Only the tests are missing. This is the same for a pull request that goes to Human Review and for one that goes to Final Review.
- **The place is taken.** The next pull request waits in Auto Review. Nothing moves, nothing is parked, and nothing goes back. The order is the same as in every other queue: the active fast-track ticket, then the milestone, then the lowest pull request number. Fast track gets the next free place. It never stops a run that is already going.
- **Start.** The coordinator starts the tests, with a program and not an agent. When the card enters the column, the program runs each test workflow on the branch of the pull request with a manual run (`workflow_dispatch`). It records the pull request, the branch, the head, and the time. The test workflows do not run on a push to a pull request branch, so a pull request with several review rounds runs no tests until it is in this column.
- **Result.** The program looks up the workflow runs by the recorded head SHA. It does not use the pull request check list. A manual run (`workflow_dispatch`) is attached to the branch and to that commit, not automatically as a pull request check, so a gate that only reads pull request checks will miss it. Only the manual runs of each test workflow on that head count. A skipped run that came from a pull request event does not count, even if it is the newest check of that name. (On head `77d96006`, skipped pull-request runs at 7:08 and 7:13 PM ET sat on top of the green 7:00 PM ET runs, and a gate that reads the latest check of that name would miss the green result.) A result for another head does not count. A skipped run is not a pass: the head needs a green manual run of each test workflow.
- **Green.** The card goes to Ready, and the place is free at once.
- **Red.** A failed, canceled, or timed-out run sends the card to In Progress. The pull request becomes a draft and loses the `merge-ready` label in the same step. The coordinator comments one time for that head. The comment names the failed job, links the run, and quotes the end of its log. The worker gets the same text. There is no automatic second try. The place is free at once.
- **The head changes.** If the pull request has a new head while the tests run, the coordinator cancels the run and the card goes back to Auto Review. The automated review looks at the new head. The place is free. A result for the old head is ignored, even when it is green.
- **A run that does not finish.** Each test job has its own time limit of 25 minutes, so a hung test ends as a red result. If a run does not start or does not report within 35 minutes, the coordinator cancels it and starts the same workflows one more time on the same head. If that also gives no result, the card stays in the column, and the coordinator tells the maintainer which cards wait behind it. See [Checks that do not finish](review.md#checks-that-do-not-finish).
- **Labels.** There is no `run-ci` label. Bots must not invent a replacement. Delete the label and take it off every pull request once the workflows no longer read it.

The pre-merge tests of the top pull request in Ready run on a separate branch and do not use the CI place. This column is only about the tests on the head of the pull request. It does not change which pull requests pass through Staging.

### The issue and its pull request are in the same repo

An issue and the pull request that fixes it must be in the same repo. A closing link across repos, such as `Fixes owner/repo#N`, does not close the issue in the way that the swarm expects. Example: tangentswarm #107 stayed open in Active after methodology #111 merged.

If the work of an issue belongs in a different repo:

- Close the first issue with a link to a new issue in the correct repo.
- Launch the pull request from that new issue.
- GitHub can transfer an issue to a different repo in the same organization. If the transfer keeps the Project card, a transfer is permitted instead of a close and a new issue.

The swarm enforces this rule in two places:

- The launcher of the methodology board (Project 6) refuses to launch a worker if the pull request would be in a different repo from its issue. It tells why.
- Backstop: when a pull request merges and closes an issue of a different repo on the same board, the swarm closes that issue and moves its card to Done.

### Move cards without a lost step

To go into Auto Review is one action: move the card, mark the pull request ready, request an automated review of the current head, and record the head that you sent for review. A card in Auto Review without a review request or a review on its current head is a stall. A change that has used 10 Codex rounds without a clean pass does not go back to Auto Review. The coordinator moves the pull request to Needs Input. It does not start the post-check. See [Round limit](review.md#round-limit) and step 7 of the loop.

Sometimes the automation does not do a step because the worker is busy. Then it records the delayed step, with the pull request, the head, and the time. It is retried on later webhook events and on the `swarm-promoted` poll, until the worker is idle or a newer push replaces the delayed step. Then it does the delayed step on the current head. Those later passes also look at In Progress cards, not only at Auto Review cards. An idle worker whose head is newer than its last review goes through the pre-check and into Auto Review. If the change has already used 10 Codex rounds without a clean pass, it goes to Needs Input instead. It does not go back to Auto Review, and the coordinator does not start the post-check.

A push after the head that the coordinator checked sends a Human Review card back to In Progress. The post-check of the coordinator names the commit that it checked. Thus it is easy to see an old pass.

## Triage

Every board has a Triage column, including the board that tracks this methodology. New issues, complaints, proposals, and new rules go in Triage. The manager agent of the board triages. It approves a sensible issue into Backlog, merges duplicates into one issue and closes the others as duplicates, and closes an issue that is not worth doing, all without asking the human. The human is asked only for real input: a decision about product direction, spending money, or a security trade-off. An issue that waits for that kind of decision stays in Triage with a one-line question for the human. An approval that only confirms a sensible change is not a decision for the human.

The manager agent triages like this:

1. It groups the issues that ask for the same thing. It keeps the clearest or broadest one, copies the useful details of the others into it in a comment, and closes the others as not planned with the comment "Duplicate of #N".
2. It moves each sensible issue that remains to Backlog. A `fast-track` label is added only when the human says to ship it, or when the issue is a fix for a stall of the flow.
3. It closes an issue that is not worth doing, with a short reason.
4. It leaves an issue in Triage only when the human must decide, and writes the one-line question on the issue.

When the manager agent merges or closes issues this way, it tells the human once, in a short list. It does not ask first.

Finished pull requests that wait on the human stay in Human Review. Other finished pull requests that wait on a merge stay in Final Review. Draft pull requests that wait on an answer stay in Needs Input.

New issues and complaints go into Triage. A feature request title says what the thing should do, and uses "should". Example: "PTW mouse back button should undo the last annotation while dictating". A plain present-tense title is a bug report: a complaint about current behavior. The pull request that implements a feature is titled as an imperative. Example: "Make the back button undo the last annotation while dictating". See [working-agreements.md](working-agreements.md#issue-and-pull-request-titles).

Each issue must give the code context for the related component and tell why the problem occurs. It must give two to four numbered fix options with a recommendation. A symptom and the expected behavior are not sufficient. The maintainer must be able to select with one comment.

Each issue must also include a mockup of how the change should look or work, whenever that is possible. Whoever writes the issue does the mockup. The usual form is a heading `## Screenshot / mockup` near the top of the body, then a PNG of the wanted UI or of today versus wanted, with alt text, and a short caption that starts "Mockup, not staging." The caption says what is made up and what the picture shows. When a picture is not the right form, use a mermaid diagram or a text sketch. If a mockup is not possible, say why. Examples: [platform #506](https://github.com/tangentcode/platform/issues/506) and [platform #498](https://github.com/tangentcode/platform/issues/498).

Work starts as an issue in Triage. The manager agent decides it, or writes options in a comment on the issue when the human must decide. The human decides in a comment, or by a move of the issue to Active or to Backlog. A comment is the instruction for what to build. Edits to that comment also count. The coordinator sends the comment of the human to the manager agent. A move to Active, with no comment, is sufficient approval to start the worker.

Then the manager agent does one of these:

1. It writes its questions on the issue and keeps the card in Triage, unless the human already moved the issue to Active.
2. It writes a brief and moves the card to Backlog, unless the human already moved the issue to Active. The coordinator starts a coding worker from that brief. The branch of the worker starts from main, and the base of the pull request is main.

If the human moves the issue to Active while questions are still open, the worker does not wait. It takes the default or recommended answer, builds that answer, and states the default in the pull request body. The card does not go to Needs Input for those questions.

Parked items stay parked until the human says otherwise. Product choices belong to the manager agent. The coordinator does not make product choices.

## The loop

1. An issue goes into Triage. The manager agent writes options. The human decides in a comment, or by a move of the issue to Active or to Backlog.
2. The manager agent writes a brief, or it first asks questions on the issue in Triage. If the human moved the issue to Active, the coordinator starts a worker even when questions are still open. In that case the worker takes the default or recommended answer. The worker makes a branch from main, pushes a first commit, and stops.
3. The coordinator opens a draft pull request from that branch against main, with a closing link. It assigns the issue on the Project 4 card or as the assignee, copies the labels and the milestone of the issue onto the pull request, and moves the issue card to Active, or keeps it there. The pull request card moves to In Progress. After the pull request is open, the issue is never in Active without a link. If the worker took a default answer, the pull request body states which default it took. Then the worker pushes code with tests to the pull request.
4. The coordinator does its pre-review check (see [review.md](review.md)).
5. The coordinator marks the pull request ready, moves the card to Auto Review, and requests an automated review.
6. For each P1 or P2 finding, the coordinator changes the pull request to a draft, moves the card to In Progress, and sends the finding to the worker with the root-cause rule. The worker fixes the finding and pushes. The coordinator examines the fix, resolves the thread, and goes back to step 5.
7. After 10 Codex rounds without a clean pass, the coordinator does not request another review. It moves the pull request to Needs Input, with a question on the pull request that says it has had 10 Codex rounds without passing and lists the open findings. See [Round limit](review.md#round-limit).
8. When there are no more P1 or P2 findings, the coordinator does the post-review check. If the post-check passes, the pull request moves to Ready. If a person can see the change, it first goes through the preview check: the swarm deploys it on a preview site of the real app, checks the feature there, and takes the screenshots there. Only a pass moves it to Ready. A fail sends it back to In Progress. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app). The coordinator does not merge it into the staging branch, deploy it, or run the gate yet.
9. When fewer than two pull requests with the `human-review` label are in Staging, the coordinator starts the pull step under the shared lock, as part of the just-in-time cascade. See [The just-in-time cascade](review.md#the-just-in-time-cascade). It takes the next clean Ready pull request that has the `human-review` label, in Ready order, and it does not pull a pull request headed for Final Review into Staging. Clean means it merges, by `git merge-tree`, with main, the staging branch (`work`), and every Human Review and Staging pull request. The tools cache that conflict map per head SHA. If necessary, it merges main into that pull request, and the worker makes any code fixes. Then it merges the pull request into the staging branch. That work merge refuses on a conflict or on conflict markers. Then it deploys staging again, confirms the served `.deploy-sha`, and runs `hr-gate --apply`. Those expensive steps happen only at pull time. Never rebase or rework a pull request just to fill Staging. The fill must never stall, and must never grow Staging past two human-review pull requests, because of Final Review pull requests or empty Final Review slots. If the lock is busy, this step queues a rerun. The process that holds the lock drains that rerun before it exits.
10. For each change that a person can see, screenshots or frames go into the pull request description. They come from the preview check of step 8, not from an isolated component page such as a local Vite harness. Existing screenshots count, also from an older head. Do not take them again. The description also tells where and how to see the change. The pull step checks that the body is complete before the pull request enters Staging.
11. The coordinator runs the full gate in [review.md](review.md) only during the pull step. If the gate passes, the pull request goes to Staging. If the gate fails, the coordinator first restores the staging branch to the last admitted stack (the Final Review and Human Review pull requests, the Staging pull requests, and the pulls in a [screenshot wait](review.md#screenshot-waits)) and deploys that stack again. It removes only the failed candidate. Then the failed pull request goes back to In Progress with the reason, and the coordinator tries the next pull request in Ready. Do not leave a failed candidate on the staging branch. A gate that fails only on the screenshots (condition 7a) is a wait, not a failure. See [Screenshot waits](review.md#screenshot-waits). A pull request does not enter Staging until the Linux checks on the current head are green and the staging environment is verified to serve the correct commit.
12. When a slot opens in Final Review or in Human Review, the coordinator promotes the first eligible Staging pull request after only the cheap check in [Promotion from Staging](review.md#promotion-from-staging). A pull request with the `human-review` label goes to Human Review. Every other pull request goes to Final Review. This does not run the full gate again.
13. When a pull request enters Final Review, the swarm script wakes the manager agent of the board with a plain HTTP call. Until a board has a Final Review column, the same wake applies when a pull request without the `human-review` label enters Human Review. See [Who the tools wake](tooling.md#who-the-tools-wake). In Final Review, the manager agent of the board approves the change and merges it to main, or moves the card to In Progress to send it back. In Human Review, the human reviews the change and merges it to main, or moves the card to In Progress to reject it. Then the change goes back to step 6. A comment in Human Review does not move the card.
14. When a Final Review or Human Review pull request leaves, because it was merged or sent back, the coordinator runs the just-in-time cascade in one serial pass under the shared lock. See [The just-in-time cascade](review.md#the-just-in-time-cascade). If a Human Review slot opened, it first fills that slot from Staging, after only the cheap check. If a Final Review slot opened, it fills that slot from Ready, with a pull request that does not have the `human-review` label, and it does not pre-merge that pull request into Staging. Every merge to main, including a Final Review merge by the manager agent, is put onto the staging server promptly, and the pull requests in Staging and in Human Review are re-updated against the new main so they stay ready to merge cleanly. Then, while fewer than two pull requests with the `human-review` label are in Staging and a clean labeled Ready pull request is available, the coordinator pulls the next such pull request into Staging. It never pulls a Final Review pull request into Staging, and it never grows Staging past two human-review pull requests because Final Review has empty slots. Never rebase or rework a pull request just to fill Staging. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. If the lock is busy, it queues a rerun. The process that holds the lock drains that rerun before it exits.
15. Do not merge, deploy, or gate a pull request that is still in Ready, except the pull step itself, a pull in a [screenshot wait](review.md#screenshot-waits), and the follow-up evidence case in [Blocked work](#blocked-work). Prepare only one Ready pull request at a time. Do not run the full gate again on a pull request that is already in Staging. After a merge to main, check only that each Staging pull request still merges with main, and send a merge-main relay only to the pull requests that conflict. See [After a merge to main](review.md#after-a-merge-to-main). Do not make speculative rebased copies of every pull request. Do not merge the whole queue again after every merge to main. If a pulled pull request conflicts with a Final Review or Human Review pull request, prefer the next pull request in Ready that does not. Make a speculative rebase only if no pull request in Ready fits, and make only one at a time. If the manager agent or the human rejects a pull request in Final Review or Human Review, make each affected Staging pull request again without the rejected work, one at a time.
16. If Human Review becomes empty while work with the `human-review` label continues, the swarm manager immediately tells the reviewer. It gives the next pull request and the time when it will be ready. It also fills Human Review from Staging at once, up to two pull requests with that label, and then, while fewer than two such pull requests are in Staging, starts the pull step for the next clean labeled Ready pull request. It does not tell the human when Final Review is empty. The manager agent fills Final Review from Ready and merges from it.

A webhook event does not run the gate for a draft pull request, or for a pull request that is in Ready and has not been pulled. The hook makes those checks before it makes any API call. It also ignores repeated CI events for the same head. The hook uses the API quota of the bot app. It falls back to the human account only when the app quota fails.

A gate check, a promotion from Staging, and a merge into the staging branch take one shared lock, `~/.cache/swarm-serial.lock`. Only one of these operations runs at a time. The just-in-time cascade holds that lock for the whole run. If the lock is busy, the second caller queues a rerun. The process that holds the lock drains every queued rerun before it exits. Gate operations skip draft pull requests and pull requests that are still in Ready. See [The just-in-time cascade](review.md#the-just-in-time-cascade).

### Pull requests that do not target main

The human can approve a change that targets another long-lived branch, such as a deploy tools branch. It follows the same loop. It skips only the steps that cannot apply. For a change that cannot go to staging, the check that its pull request names replaces the deploy conditions of the gate. An example is the test suite of the tools, run and recorded on the current head. "Can merge into main" becomes "can merge into its base". A skipped step never means that the loop stops. After a clean automated review, the coordinator still does its post-check. The pull request then moves to Ready. The coordinator runs the gate only when it pulls the pull request into Staging. A Human Review slot still fills from the front of Staging.

Each pull request card gets a status in the same action that adds it to the board. A later pass of the webhook or the `swarm-promoted` poll finds each open pull request whose card has no status. It also finds each pull request whose latest automated review of the current head is clean but has no post-check after it.

## Definition of ready

An issue is ready for a worker when:

- The issue is approved. The manager agent moved it to Backlog, or the human decided what to build in a Triage comment, or moved the issue to Active or to Backlog.
- It gives the goal, the approach, and what is out of scope.
- It has acceptance criteria that a person can check.
- It has the choices of the human in it, when the human made any. For an issue that the manager agent approved, it states that the manager agent approved it.
- The work is not started only to wait behind other work. Start new first-implementation work from Active issues so that Ready stays fed. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. See [Coding agent slots](review.md#coding-agent-slots).
- It does not depend on unmerged work, or the issue names the dependency. If its finished pull request still waits on that work, and that work is not yet in Human Review or in Staging, the pull request does not enter the Staging column.

## Definition of done

A change is done when:

- The manager agent or the human merged it to main.
- Its tests passed on the final head, and the worker reported the counts.
- Each review finding is fixed at its root cause, and the neighboring cases have tests.
- It was merged into the staging branch, and staging was verified to serve it. If it changed something that a person can see, the pull request has screenshots or frames from the preview of the real app. Existing screenshots count, also from an older head.
- No review threads are open.

## Just-in-time review

Final Review and Human Review are the last columns before a merge to main. Human Review is a buffer for the attention of the human. It holds exactly two pull requests whenever two prepared pull requests with the `human-review` label are available, and never more than two. Staging exists only to keep two more of those pull requests ready, so the human never has to wait. Final Review holds exactly two pull requests whenever two prepared pull requests without that label are available, and never more than two. Those pull requests come from Ready, not through Staging. The manager agent does not need a pre-staged buffer, because it does not have the human's attention constraint. It may put a Final Review pull request on staging when it needs to check something, then merges it itself. The two columns have separate slots. A pull request in Final Review or in Human Review must never conflict with main, or with any other pull request in those two columns. See the flow in [review.md](review.md#just-in-time-review-flow).

This rule, from 2026-11-13, replaces the 2026-11-12 two-slot and ready-next rules where they differ. The 2026-12-04 change adds Final Review and keeps Human Review for labeled work. Later on 2026-12-04, Staging's two-pull-request buffer was limited to Human Review, and the staging server was required to stay current with main. The top priority is always to refill Human Review when an item leaves it, so the human never waits. Final Review is refilled from Ready when a slot opens.

Use independent pull requests when you can. A pull request is independent when it merges cleanly onto main, has no unmerged commits of another Final Review or Human Review pull request, and merges cleanly together with each Final Review and Human Review pull request. The manager agent or the human can merge or reject each independent pull request with no effect on the others.

Staging exists only to keep two pull requests ready for Human Review, so the human never has to wait. This column was formerly named Pending. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging. Clean means it merges, by `git merge-tree`, with main, the staging branch (`work`), and every Human Review and Staging pull request. The tools cache a conflict map per head SHA. Pull requests headed for Final Review do not enter Staging and are not pre-merged into the staging branch. The manager agent may put one on staging when it needs to check something, then merges it itself. The expensive steps (the work merge, the redeploy, and the gate) happen only at pull time. Never rebase or rework a pull request just to fill Staging. Do not pre-merge Ready pull requests in bulk: that made every merge to main conflict with the speculative branches. The fill must never stall, and must never grow Staging past two human-review pull requests, because of Final Review pull requests or empty Final Review slots. Blocked pull requests can also sit in Staging, but they do not count toward that target of two, and they do not stop a promotion or a pull step. A pull that is merged into the staging branch, but waits only for a worker, for example for its screenshots (condition 7a), is also blocked. It does not count toward the target of two, so the cascade can pull the next clean labeled Ready pull request. See [Screenshot waits](review.md#screenshot-waits). Each Staging pull request is already merged into the staging branch, deployed, and verified on the staging environment. CI is green. The body is complete. All gate conditions pass. These full checks run one time, at Staging entry. Moving the first eligible Staging pull request to Human Review is a card move after a cheap check: the head did not change since the gate, the pull request still merges with main and with each Human Review and Staging pull request, and no person commented after the gate, except comments that the coordinator cleared. See [Promotion from Staging](review.md#promotion-from-staging). The staging server must always reflect current main plus the pull requests in Staging and in Human Review, and the pulls in a [screenshot wait](review.md#screenshot-waits). Every merge to main, including a Final Review merge by the manager agent, must get onto the staging server promptly. After each of those merges, the pull requests in Staging and in Human Review are re-updated against the new main so they stay ready to merge cleanly. When a pull request enters Staging, its merge into the staging branch is the dry run for its merge into main. Do these merges in order, one at a time.

Ready is a board column between Needs Input and Staging. It is the buffer of finished pull requests that wait to be pulled into Staging. A pull request in Ready is finished: its first-implementation worker is done, the automated review is clean, and the post-check of the coordinator passed on the head. Thus Ready means that the automated review is clean and a MinBot pass comment names the exact head. If a person can see the change, the preview check also passed on that head. It is not merged into the staging branch, not deployed, not gated, and not on the staging environment. The one exception is a pull in a [screenshot wait](review.md#screenshot-waits). Finished work piles up in Ready, because a merge is easier than a first implementation. Agents work Active issues until their pull requests are in Ready. Staging pulls from Ready just in time. If the maintainer marks a pull request urgent, that pull request becomes the next Staging pull. Pull requests in Ready otherwise wait in this order: the one active fast-track pull request first, if it is in Ready, then those with a milestone, ordered by the milestone, then those with the fewest conflicts with the current stack, then the oldest. See [Fast track](review.md#fast-track) and [Coding agent slots](review.md#coding-agent-slots).

The work merge, the redeploy, and the gate run only at pull time, and only one pull at a time. When fewer than two pull requests with the `human-review` label are in Staging, the coordinator takes the next clean Ready pull request that has that label, under the shared lock in [review.md](review.md#the-just-in-time-cascade), in Ready order. It does not pull a pull request headed for Final Review into Staging. Clean means it merges, by `git merge-tree`, with main, the staging branch (`work`), and every Human Review and Staging pull request. It merges main into that pull request if necessary. The worker of that pull request makes any code fixes. Then the coordinator merges the pull request into the staging branch, deploys staging again, verifies the served `.deploy-sha`, and runs the gate. If the gate passes, the pull request goes to Staging. If the gate fails, the coordinator first restores the staging branch to the last admitted stack, with the pulls in a [screenshot wait](review.md#screenshot-waits), and deploys that stack again. Then the failed pull request goes back to In Progress with the reason, and the coordinator tries the next clean labeled pull request in Ready. Do not leave a failed candidate on the staging branch. A gate that fails only on the screenshots (condition 7a) is a wait, not a failure. See [Screenshot waits](review.md#screenshot-waits). Never rebase or rework a pull request just to fill Staging.

When Human Review drops to 1, the coordinator runs the just-in-time cascade under the shared lock. It moves the first eligible Staging pull request into the open Human Review slot at once, after only the cheap check in [Promotion from Staging](review.md#promotion-from-staging). The active fast-track pull request, or a high-priority pull request, takes the first matching slot if it has the `human-review` label. Then, while fewer than two pull requests with that label are in Staging and a clean labeled Ready pull request is available, it pulls the next such pull request into Staging. When Final Review drops to 1, the coordinator fills the open slot from Ready with a pull request that does not have the `human-review` label. It does not pre-merge that pull request into Staging. Never rebase or rework a pull request just to fill Staging. The fill must never stall, and must never grow Staging past two human-review pull requests, because of Final Review pull requests or empty Final Review slots. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. If the lock is busy, it queues a rerun. The process that holds the lock drains that rerun before it exits. If Human Review has an open slot and Staging still has an eligible pull request, it fills Human Review first, up to two.

Do not merge, deploy, or gate any pull request other than the one that is being pulled into Staging, except the follow-up evidence case in [Blocked work](#blocked-work). A cheap `git merge-tree` check, cached per head SHA, may run on Ready pull requests to build the conflict map. The expensive steps (the work merge, the redeploy, and the gate) happen only at pull time. Do not pre-merge Ready pull requests in bulk. Do not make speculative rebased copies of every pull request. Do not merge the whole queue again after every merge to main. Never rebase or rework a pull request just to fill Staging.

After a merge to main, check only that each Staging pull request still merges cleanly with the new main. Do not run the full gate again. Send a merge-main relay only to the pull requests that conflict, and move them to In Progress. Leave the clean pull requests alone. See [After a merge to main](review.md#after-a-merge-to-main).

Prepare each pulled pull request against current main, the staging branch (`work`), the Human Review pull requests, and any Staging pull requests already there. Check that with `git merge-tree`, and cache the conflict map per head SHA. If it conflicts, prefer the next clean labeled pull request in Ready. Never rebase or rework a pull request just to fill Staging. If no labeled Ready pull request merges cleanly, leave Staging below two human-review pull requests until one does, rather than making a speculative `<branch>-vN` tip only to fill the column. Never move the branch of a card that is already in Staging, in Final Review, or in Human Review, except to re-update a Staging or Human Review pull request against a new main after a merge, so that it stays ready to merge cleanly.

A pull request is rejected when the manager agent or the human sends it back, or closes it without a merge. Each tip that is built on a rejected pull request is not valid, in Staging, in Final Review, and in Human Review. Never install it. The coordinator moves those cards out, and the worker makes a new tip from the plain branch without the rejected work. Do this one pull request at a time, under the lock. If a Human Review card was removed, tell the human that you removed it, and why.

Ready is the large buffer. In Progress holds first-implementation work and current rework, not a pile of finished changes. Of the usual 5 to 8 running coding agents, 3 to 4 always do first implementations of Active issues, on independent branches. Do not stop those agents to free a slot. The other 2 to 3 slots are reserved for revival of agents that must rework a change. Staging drops below its floor only while the next clean pull request is being prepared, or when no clean Ready pull request is available. See [Coding agent slots](review.md#coding-agent-slots).

### Stacked pull requests

Each Staging pull request may already contain the changes of the Final Review and Human Review pull requests and of the Staging pull requests ahead of it. When such a pull request moves into Final Review or Human Review, and its head still contains the changes of another pull request in those columns, it is a stacked pull request. Thus the reviewer still has two items, and the new card has no conflicts to fix. Rules:

- Each of Final Review and Human Review holds a maximum of one stacked pull request. The other pull request in that column is not a stacked pull request.
- The head of the stacked pull request contains the commits of its base, and it merges cleanly onto main plus that base. Before the coordinator installs a new tip, it saves the plain tip as `<branch>-v0`. Thus the plain content stays available.
- The pull request body of the stacked pull request starts with this banner, before all other text. Replace A with the number of the base pull request:

  ```
  # STACKED ON #A: MERGE #A INTO MAIN FIRST

  > **This pull request contains the changes of #A.** Merge it only after #A is merged into main.
  > If #A is rejected, do not merge this pull request. The coordinator resets it to its plain branch,
  > without the changes of #A, before it can be merged.
  ```

- The gate fails a stacked pull request in these conditions. The banner is missing or not at the top. Or its head contains the commits of a Final Review or Human Review pull request but has no banner. Or its base was closed without a merge or went out of Final Review or Human Review.

If the manager agent or the human merges the base, the coordinator makes sure that the stacked pull request still merges cleanly onto main. If it does, the coordinator removes the banner. No other change is necessary. If it does not, the coordinator moves the stacked pull request out of Final Review or Human Review to In Progress. For example, this occurs when the base was squash-merged and the stacked pull request still has the original commits of the base. The coordinator asks the worker to make the pull request again on the current main without the commits of the base. Then it goes through the normal loop again.

If the manager agent or the human rejects the base (closes it without a merge, or sends it back so that it goes out of Final Review or Human Review), the stacked pull request must never merge with the changes of the base. The coordinator acts immediately, before anyone can merge the stacked pull request:

1. It moves the card of the stacked pull request out of Final Review or Human Review to In Progress. This step is first, so that nobody moves the branch of a card in Final Review or Human Review.
2. It resets the branch to the saved plain tip (`<branch>-v0`) and removes the banner. If there is no saved plain tip, it asks the worker to make the pull request again on main without the commits of the base.
3. It does the normal loop again on the new head. Then the pull request can move to Ready again as an independent pull request.

The same reset applies to each Staging pull request that included the rejected work. Move those cards out of Staging and prepare them again, one at a time, under the lock.

## Live workers

A card in In Progress must have a live worker that does the work. A shell window or a saved session is not a live worker. A pull request in Ready, Staging, Final Review, or Human Review is different: its coding agent is idle, so it is closed with `/exit`. Its tmux window, its shell, its saved session, its branch, and its worktree stay, so a reserved revival slot can start the agent again with feedback. Never kill the window or its processes to close an agent. An exited agent does not count toward the Claude cap. See [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit).

- When a first-implementation worker finishes, the pull request moves toward Ready, and the coding agent is closed with `/exit`. The tmux window, the saved session, the branch, and the worktree stay. Then the next Active issue starts, in a new-work slot. A card that waits on a decision of the human moves to Needs Input, with the open question in a comment. There is one exception. If the human already moved the issue to Active with those questions open, the worker takes the default or recommended answer. It states the default in the pull request body. The card does not go to Needs Input for those questions. A card that waits on another change does not enter the Staging column. It names that change, and it waits until the blocker is in Final Review, is in Human Review, is in Staging, or has merged. An issue card that has no pull request yet, and that the human did not move to Active, goes back to Triage, with the question in a comment. A pull request that returns to In Progress for rework uses a reserved revival slot. Its agent starts again in its tmux window, from its saved session (`claude --resume <session>`, or `claude --continue`).

- A worker that ends its turn with a question about the next step is not finished. The coordinator answers the question, or sends it to the correct owner, in the same scan. It does not keep the card in In Progress without a worker.
- A resume that fails is a board event. The coordinator reads the result of the resume. If no worker started, the coordinator starts one, or moves the card out of In Progress.
- Each scan compares In Progress cards with live workers. A card without a live worker, or with an idle worker and no new push, is a stall. The scan fixes it in the same run.

## Blocked work

A change that is finished but waits on another change does not enter the Staging column, and it is not pulled from Ready, until the blocker is in Final Review, is in Human Review, is in Staging, or has merged. Then the coordinator can prepare it as a stack on that work. Its pull request body names each blocker on its own line, in a fixed form such as `Blocked by #N`. Then automation can read it. Notes in the session of a worker do not count. An issue that no pull request started yet stays in Backlog, also when it waits on other work. It uses the same `Blocked by #N` lines in its body.

Each time a pull request merges, the automation of the coordinator looks for waiting cards that name it or the issue that it closes. When all the blockers of a card merged, the coordinator rebases the branch or merges main into it if that is necessary for the worker to continue. If the worker is already done, the card can move to Ready and be pulled into Staging when it merges cleanly, by `git merge-tree`, with main, the staging branch (`work`), and every Final Review, Human Review, and Staging pull request. When all the blockers of a Backlog issue merged, the coordinator reports that the issue is ready for a worker. The periodic scan counts a waiting card whose blockers all merged as a stall, not as a wait. It reports each Backlog issue whose blockers all merged.

A change that waits on a person or on the environment does not go to Staging. Examples: a decision, missing configuration, credentials, or a service that staging does not have. Change the pull request to a draft and move the card to Needs Input. Write a comment that names what is missing and who must supply it. When the answer or the missing item arrives, the loop continues as the gate in [review.md](review.md) tells. If the human answers in a comment on the pull request or the issue, that comment is the answer: the coordinator picks it up, sends the answers, and moves the card to In Progress. A comment that is not an answer does not move the card. The human can also move the card to In Progress.

A block must point in one direction only. Sometimes a change cannot show its evidence itself. For example, it adds code that nothing on the screen uses yet. Then the screenshot must come from the follow-up change that uses the code. The follow-up must not wait for the first change to merge, because the first change cannot enter Ready or Staging without that evidence. That is a circular wait, and the two changes do not move. This case is an exception to two rules: a pull request is not usually pulled until its blocker is in Staging, is in Final Review, is in Human Review, or has merged, and the staging branch usually receives only the one pull request that is being pulled. Do this:

- Start the follow-up immediately, as a separate issue. Then each change has its own Active card and its own pull request in a flow column. The branch of the follow-up starts from main, with the branch of the first change merged into it. Its pull request targets main and names the first change as its blocker.
- The preview check takes the two as one ordered pair: first the original change, then the follow-up, onto its copy of the staging branch. It deploys that pair to the preview site, takes the screenshots, and puts them in both pull request descriptions. If the check passes, both move to Ready.
- Under the shared lock, the coordinator pulls the two as one ordered pair: first the original change, then the follow-up, onto the current stack. It deploys that combined stack and runs the gate on both.
- If the first change cannot be demonstrated without the follow-up, both must pass the gate on that combined stack before either stays in Staging. If either fails, restore the previous admitted stack, deploy it again, and move the failed pull request back to In Progress. The other pull request does not enter Staging in that attempt.
- If both pass, the first change enters Staging, and the follow-up enters Staging immediately after it, as the next item on the stack.
- On each scan, the coordinator makes sure that the blocker of each waiting card can move forward without that card. If the blocker cannot, the coordinator immediately breaks the cycle in this way.


### Blocked on the staging environment

Sometimes a change is finished and reviewed, but staging itself has a fault that the worker cannot see into. For example, each file write gives a server error, but reads and other requests work, and the worker cannot read the server logs. The worker cannot take the necessary screenshots. Thus the change cannot pass the gate.

The same rules apply to a fault on a preview site. Then the change cannot pass the preview check, and when the fault is fixed, the card goes back into the loop at step 8.

- The worker stops and removes all that it made on staging. It ends its turn with a status line that says that it is blocked on staging. The line gives the symptom, the request that fails, and the causes that the worker examined and found not true.
- The coordinator counts that line as a handoff, not as a finished turn. In the same pass, it sends the symptom to the person who operates staging (the operator role, or the human if nobody else can read the server logs). The pull request changes to a draft, and the card moves to Needs Input. The comment names the staging fault and who must fix it.
- When the operator says that the fault is fixed, the coordinator tries the failed request itself. Then it tells the worker to finish the screenshots. The card goes back into the loop at step 10.
- A scan that finds a worker blocked on staging, with no message to the operator yet, counts it as a stall.

A staging fault also blocks all other changes that need screenshots on staging, and a preview fault blocks all other changes that wait for that preview site. Thus the coordinator reports the fault one time, names each change that waits on it, and continues all of them when the fault is fixed.

## Incident reports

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

On 2026-11-07, the target is to replace the Actions SSH deploy jobs with a signed GitHub push webhook. This work is not finished. This section does not say that the listener operates now.

A small listener on the shared build machine verifies `X-Hub-Signature-256` with a secret that is not in git. It accepts pushes to main and to the staging branch. It sends 202 immediately and puts the existing deploy targets in a queue under the deploy lock of the machine. It records each run. A push to main deploys the production targets again after the maintainer merges. A push to the staging branch deploys the staging targets again. The manager agent may merge a Final Review pull request to main. Bots still never deploy production themselves, except where a project already deploys automatically when main changes.

This stops the use of Actions minutes for deploy jobs, but not for tests. The rollout must tell where to read the deploy logs and how to send a push again. Then it must test a ping and a push that is sent again against the served commit.
