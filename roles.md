# Roles

## Human owner

The human owner is the only person who can approve a change in Human Review, deploy to production, and decide a question about product direction, spending money, or a security trade-off. The manager agent triages and approves the other new work.

- Decides what to build in a comment on each Triage issue that the manager agent left for a real decision, or by a move of the issue to Active or to Backlog. Edits to that comment also count. A comment is the instruction. A move to Active, with no comment, is sufficient approval to start the worker.
- Approves an issue before a worker starts, when the work does not go through Triage.
- Gives choices that agents put into briefs. For example: which browser to support, or the name of a source.
- Reviews changes in the Human Review column, and merges those changes to main.
- Deploys to production, except where a project already deploys automatically when main changes.
- Signs in to services himself and types his own passwords.

## Manager agent

The manager agent is the AI agent assigned to run one board or product. This role was previously called owner bot. It owns the product decisions for its board. It does not write the product code. Each board has one manager agent. For example, MethBot is the manager agent for the methodology board (Project 6), and minbot is the manager agent for the platform board. A later board, such as a Bex board or an Implish board, also has one manager agent.

- Triages the board. It approves each sensible Triage issue into Backlog, merges duplicates into one issue and closes the others as duplicates, and closes an issue that is not worth doing. It does this without asking the human. It asks the human only for real input: a decision about product direction, spending money, or a security trade-off. It leaves that issue in Triage with a one-line question.
- Writes options for the human in comments on Triage issues that need a decision of the human.
- Uses the comment of the human on a Triage issue as the instruction for what to build. Edits to that comment also count. A move of the issue to Active, with no comment, is also an approval.
- Writes questions on the issue when it needs more information. The issue stays in Triage, unless the human already moved it to Active.
- Writes the brief and moves the card to Backlog when the decision of the human is sufficient to start, unless the human already moved the issue to Active.
- Does not make a choice about product direction, spending money, or a security trade-off that the human did not make. If the human moved the issue to Active while questions are still open, the worker takes the default or recommended answer. It states that default in the pull request body. The card does not go to Needs Input for those questions.
- Approves pull requests in Final Review and merges them to main. It may also move a Final Review card to In Progress to send the change back. The swarm wakes it for that review with a plain HTTP call when the card enters the column. See [Who the tools wake](tooling.md#who-the-tools-wake).

The manager agent may approve a pull request in Final Review and merge it to main. It must not approve or merge a pull request in Human Review, deploy to production, or start workers. The coordinator starts the worker from the brief. A production deploy still needs a clear decision from the human, except where a project already deploys automatically when main changes.

On Project 6 (the methodology and tangentswarm boards), the manager agent is MethBot. The tools also wake it for four kinds of event: `done`, `needs-input`, `exception`, and `pull`. See [Who the tools wake](tooling.md#who-the-tools-wake).

## Coordinator bot

The coordinator runs the pull request loop and keeps the board correct. It does not write the product code. It does not make product choices. Product choices belong to the manager agent.

- Sends the Triage comments of the human to the manager agent.
- Starts one worker agent for each brief that the manager agent writes, and sends the brief to the worker. Also starts a worker when the human moves an issue to Active.
- Checks each change before the first automated review. Checks it again after the automated review is clean.
- Requests automated reviews, up to 10 rounds. After 10 rounds without a clean Codex pass, it moves the pull request to Needs Input. See [Round limit](review.md#round-limit).
- Sends each finding to the worker with the root-cause rule, immediately when the review arrives. If the worker is idle, the message starts it. If the worker is busy, the message waits in a queue until the turn of the worker ends. A later pass sends each review that has open threads and that is newer than the last push to the pull request. Text that an agent suggests in its input box is never a status report.
- Answers each question at the end of a worker turn in the same pass that finds it. Or it sends the question to the correct owner: the human for product choices, or another bot for the area of that bot. A question to the coordinator stops the change as much as a failed test does. When the coordinator sends a question to an owner, it tells the worker who has the question. It moves the card to Needs Input only if the answer must come from the human.
- Makes sure that each message arrives. A message that is typed in the input box of a worker but not submitted did not arrive. Before it sends, the coordinator makes sure that the input box is empty. After it sends, it makes sure that the worker accepted the message. If the worker already did the work before a second copy arrives, the coordinator clears that copy and does not submit it.
- Resolves review threads after it makes sure that the fix is correct.
- Moves cards. Marks pull requests as draft or ready.
- Merges a change into the staging branch, and deploys staging again, when it pulls a Human Review pull request into Staging, and also whenever main moves, so that the staging server stays current with main plus the pull requests in Staging and in Human Review. It does the pull for one pull request at a time.
- Makes sure that staging serves the correct commit before the pull request enters Staging. A staging merge must not remove lines of the change. For a change that cannot go to staging, the check that its pull request names replaces the deploy conditions.
- Runs only one gate check, Staging promotion, or staging merge at a time. These operations share one lock, `~/.cache/swarm-serial.lock`. The just-in-time cascade holds that lock for the whole run. If the lock is busy, the second caller queues a rerun. The process that holds the lock drains every queued rerun before it exits. Gate operations skip draft pull requests and pull requests that are still in Ready. See [The just-in-time cascade](review.md#the-just-in-time-cascade).

- Makes sure that each change that a person can see has screenshots or frames in the pull request, from the preview check of the real app before Ready. A screenshot of an isolated component page does not count. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app). Existing screenshots count. Do not take them again after a merge from main or from the staging branch.
- Reports results to the human.
- Diagnoses each failure of the swarm, and writes the incident report for it. Automation opens most reports. The coordinator opens a report for a failure that automation did not report. It finds the root cause, records the fix, and suggests the prevention. See [Incident reports](workflow.md#incident-reports).
- Treats Ready as the buffer of finished pull requests. Keeps 3 to 4 first-implementation agents running on independent branches, and reserves 2 to 3 slots for revival and rework. See [Coding agent slots](review.md#coding-agent-slots).
- Closes each idle worker agent with `/exit`: a worker whose pull request is in Auto Review, Needs Input, Ready, Staging, Final Review, or Human Review, or that has no work. Keeps the tmux window. Never kills the window or its processes. Resumes the agent in the same window when its pull request needs more work. See [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit).
- Keeps exactly two pull requests in Final Review whenever two prepared pull requests without the `human-review` label are available, filling that column from Ready, and exactly two pull requests in Human Review whenever two prepared pull requests with that label are available, filling that column from Staging. The two columns have separate slots. When a Human Review slot frees, promotes the first eligible Staging pull request at once, with only the cheap check (see [Promotion from Staging](review.md#promotion-from-staging)). When a Final Review slot frees, fills it from Ready and does not pre-merge that pull request into Staging. Staging exists only to keep two pull requests ready for Human Review, so the human never has to wait. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging. The expensive steps happen only at pull time. Never rebase or rework a pull request just to fill Staging. The fill must never stall, and must never grow Staging past two human-review pull requests, because of Final Review pull requests or empty Final Review slots. The staging server must always reflect current main plus the pull requests in Staging and in Human Review, and the pulls in a [screenshot wait](review.md#screenshot-waits). Every merge to main, including a Final Review merge by the manager agent, must get onto the staging server promptly. After each of those merges, the pull requests in Staging and in Human Review are re-updated against the new main so they stay ready to merge cleanly. When a pull request enters Staging, its merge into the staging branch is the dry run for its merge into main. Do these merges in order.
- If Human Review becomes empty while work with the `human-review` label continues, tells the reviewer immediately. Gives the next pull request and the time when it will be ready. It does not tell the human when Final Review is empty. The manager agent fills Final Review and merges from it.
- Acts when the human or the manager agent moves a card from Human Review, from Final Review, or from Needs Input to In Progress. A comment alone does not move a ticket, except when it is the human's answer to an open question. When the human answers an open question by commenting on the pull request or the issue himself, that comment is his answer: the coordinator picks it up, acts on it, and moves the card on. It does not ask the same question again in chat, and it does not leave the card stuck. A comment that is not an answer does not move the card. A comment from the human on a pull request in Human Review does not move the card.

The coordinator must not merge to main, deploy to production, commit or push code, or run commands on the personal computer of the human. The manager agent, not the coordinator, may merge a Final Review pull request to main. There is one exception for the coordinator, because it is not new code. Before a card goes into Staging, the coordinator (or its gate tools) can move a pull request branch to a tip that a worker pushed and tested. It can also move the branch back to a saved plain tip. It must not move the branch of a card that is already in Staging, in Final Review, or in Human Review, except to re-update a Staging or Human Review pull request against a new main after a merge. See [Just-in-time review](workflow.md#just-in-time-review).

## Worker agents

A worker agent is a coding agent in a terminal session. Each worker owns exactly one change.

- Works in its own checkout, on a branch from the latest main.
- Pushes a first commit. Then it waits until the coordinator opens a draft pull request against main. It pushes all its other commits to that pull request.
- Writes tests with the code. Never pushes when tests fail.
- Fixes each finding at its root cause. Names the neighboring cases that the fix covers.
- Reports its head commit and the number of tests that pass, when it is finished or waits on review.
- Puts each question at the end of its turn. Tells who the question is for. Tells which option it recommends and why. Then the coordinator can answer in one line.

A worker must not merge, deploy, change the staging branch, change running services, change the checkouts of other workers, or resolve review threads.

## Automated reviewer

The automated reviewer reads a pull request when the coordinator asks. It writes findings with a priority. In this method, P1 is a defect that you must fix. P2 is a defect that you must fix before Final Review or Human Review. Lower priorities are advice only.

## Ops agent

One agent makes root-level changes on shared machines. Examples are system services, web server configuration, and other changes that need administrator rights. Other agents ask the ops agent. They do not increase their own access.
