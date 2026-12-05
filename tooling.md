# Tooling

This page describes the tools that run the workflow on the coordinator host. The rules for the loop and the gate at Staging entry live in [workflow.md](workflow.md) and [review.md](review.md). The text of the method lives in this repository. The tools live in the swarm tools repository. Local settings and credentials stay outside every public repository.

## Board states that the tools use

The tools run the loop and the gate in [workflow.md](workflow.md) and [review.md](review.md). They use these board columns:

- **Ready** is the board column between Needs Input and Staging. It is the buffer of finished pull requests. Finished work piles up here, because a merge is easier than a first implementation. Each Ready pull request has no live first-implementation process and no open P1 or P2 findings. The automated review of the current head is clean, or a review request has timed out and the post-check of the coordinator has passed. A pull request that used 10 Codex rounds without a clean pass goes to Needs Input, not to Ready. See [Round limit](review.md#round-limit). A Ready pull request is not merged into the staging branch, not deployed, and not gated. The one exception is a pull in a [screenshot wait](review.md#screenshot-waits). It is not on the staging environment. Its agent was closed with `/exit`. Its tmux window, saved session, branch, and worktree stay, so a reserved slot can revive the agent with feedback. See [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit).
- **Staging** is the board column that exists only to keep two pull requests ready for Human Review, so the human never has to wait. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging. Pull requests headed for Final Review do not enter this column and are not pre-merged into the staging branch. This column was formerly named Pending. The option id did not change, so no card lost its status. Commands that say "Pending" in their names act on this column. Tools match columns by option id, not by name.
- **Final Review** holds exactly two pull requests whenever two prepared pull requests without the `human-review` label are available, and never more than two. Those pull requests come from Ready, not through Staging. The manager agent of the board approves these pull requests and merges them to main. It may put one on staging when it needs to check something.
- **Human Review** holds exactly two pull requests whenever two prepared pull requests with the `human-review` label are available, and never more than two. Only the human approves these pull requests and merges them to main. Final Review and Human Review have separate slots.

Staging exists only to keep two pull requests ready for Human Review, so the human never has to wait. A Staging pull request is gated, is not blocked on another change, and can go into Human Review as a card move. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging. Clean means it merges, by `git merge-tree`, with main, the staging branch (`work`), and every Human Review and Staging pull request. The tools cache a conflict map per head SHA. Pull requests headed for Final Review do not enter Staging and are not pre-merged into the staging branch. The expensive steps (the work merge, the redeploy, and the gate) happen only at pull time. Never rebase or rework a pull request just to fill Staging. The fill must never stall, and must never grow Staging past two human-review pull requests, because of Final Review pull requests or empty Final Review slots. Finished work that still waits on a blocker can also sit in Staging, as in [Blocked work](workflow.md#blocked-work). Those blocked cards do not count toward the target of two. They do not stop a promotion or a pull step.

The staging server must always reflect current main plus the pull requests in Staging and in Human Review, and the pulls in a [screenshot wait](review.md#screenshot-waits). Every merge to main, including a Final Review merge by the manager agent, must get onto the staging server promptly. After each of those merges, the pull requests in Staging and in Human Review are re-updated against the new main so they stay ready to merge cleanly. Pull requests headed for Final Review are not pre-merged into the staging branch.

## What starts the tools

Three triggers start the tools: a GitHub event, a board-move event, and a short poll by `swarm-promoted`.

### GitHub events

An event hook on the coordinator host receives events from the forge. Those events include a pull request that opens or is marked ready, and a push to a pull request. They also include a review, a CI run that finishes, and a merge to main.

The hook starts the matching tool for that event. It does not start a full coordinator run for every event. Before it makes any API call, it skips draft pull requests. It also skips Ready pull requests that have not been pulled into Staging. It ignores repeated CI events for the same head. It uses a saved copy of the board when it can.

### The board-move trigger

A move of a project card is a signal. It can mean that Human Review dropped to one pull request, that the human rejected a change, or that a question was answered. The primary trigger is a webhook for project item events. That webhook runs `~/bin/swarm-advance --cascade` at once, so a new pull request can enter Final Review or Human Review in seconds, and the rest of the chain can refill in the same run. A slow poll every few minutes is only a backup, in case an event is missed.

### The poll and other backups

`swarm-promoted` is the refill daemon. A merge or board-move webhook wakes it, and it also polls, so a missed event still refills Final Review, Human Review, and Staging. On a pass, if a Human Review slot is open, if a Final Review slot is open, or if fewer than two human-review pull requests are in Staging, it runs the same cascade as `~/bin/swarm-advance --cascade`. The pane watcher checks worker sessions about once a minute. The sanity check runs at startup, on board-change events, and about once an hour.

The older `swarm-tick` command is not the backstop. [tangentswarm #165](https://github.com/tangentcode/tangentswarm/issues/165) reports that it is no longer scheduled. This page does not claim what is on the live crontab, which was not checked for this edit.

The launcher opens a draft pull request only when its worker can start, and it checks that the worker started. A draft with no live worker does not sit in In Progress.

## Who the tools wake

When the swarm moves a pull request into Final Review, the swarm script itself wakes the manager agent of that board with a plain HTTP call to the agent's webhook. It is not an AI step. The call carries the repository, the pull request number, and the head SHA. Nothing runs while the column is quiet. Until a board has a Final Review column, the same wake applies when a pull request without the `human-review` label enters Human Review. As a safety net, the deterministic stall sweep re-wakes the manager agent for any card that has sat for more than 30 minutes in that review column with no review.

This rule is from 2026-12-05. The code is [tangentswarm #191](https://github.com/tangentcode/tangentswarm/issues/191) and the stall sweep is [tangentswarm #200](https://github.com/tangentcode/tangentswarm/issues/200). On that day, platform #696 and #728 sat unreviewed in Human Review because nothing woke the manager agent.

On Project 6 (the methodology and tangentswarm repositories), the tools also wake MethBot, the manager agent for that board, for four kinds of event:

- `done`: a worker finished a pull request
- `needs-input`: a worker asked a question only the human can answer
- `exception`: a launch or merge cleanup step failed
- `pull`: Backlog issues were queued so a worker can start

These are the `METHBOT_KINDS` in the swarm tools. Other alerts go to swarmbot.

## The pull step into Staging

Staging may also hold finished pull requests that still wait on a blocker, and those do not count toward the target of two human-review pull requests. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging. Clean means it merges, by `git merge-tree`, with main, the staging branch (`work`), and every Human Review and Staging pull request. The tools cache a conflict map per head SHA. Never rebase or rework a pull request just to fill Staging. A Staging pull request is already merged into the staging branch, deployed, verified, and gated. The staging server reflects current main plus the pull requests in Staging and in Human Review. Pull requests headed for Final Review are not pre-merged into the staging branch.

When fewer than two pull requests with the `human-review` label are in Staging, one worker takes the next clean labeled Ready pull request and prepares it. It does not pull a pull request headed for Final Review into Staging. Labeled Ready pull requests wait in this order: the one active fast-track pull request first, if it is in Ready and has the label, then milestone, then fewest conflicts with the current stack, then oldest. See [Fast track](review.md#fast-track). This preparation is the pull step. The expensive steps happen only at pull time. Only one Ready pull request is prepared at a time.

1. Merge main into the pull request if that is needed. The coding agent of that pull request makes any code fixes.
2. Merge the pull request into the staging branch, on top of the current stack: main, the Final Review and Human Review pull requests, and the Staging pull requests ahead of it. Refuse this merge on a conflict or on conflict markers. If it refuses, try the next pull request in Ready.
3. Deploy the staging environment again, and confirm the served `.deploy-sha`. A pull request does not enter Staging until this is true. For a change that cannot go to the staging environment, the check that the pull request names replaces the deploy conditions. See [Pull requests that do not target main](workflow.md#pull-requests-that-do-not-target-main).
4. Confirm that CI is green on this head, and that the pull request body is complete.
5. Run the gate at Staging entry with `hr-gate --apply`. If the gate passes, the card goes to Staging. If the gate fails because staging lacks configuration, credentials, or a required service, the tools change the pull request to a draft. They move the card to Needs Input. The comment names what is missing and who must supply it. For other gate failures, restore the staging branch to the last admitted stack, with the pulls in a [screenshot wait](review.md#screenshot-waits), and deploy that stack again. Then the card goes back to In Progress with the reason, and the worker tries the next Ready pull request. A gate that fails only on the screenshots (condition 7a) is a wait, not a failure. See [Screenshot waits](review.md#screenshot-waits).

When Human Review drops to one, `~/bin/swarm-advance --cascade` runs the whole just-in-time cascade under the shared lock. The first eligible Staging pull request moves into the open Human Review slot at once, after only the cheap check in [Promotion from Staging](review.md#promotion-from-staging). That step is a card move. It does not run the full gate again. Then, while fewer than two pull requests with the `human-review` label are in Staging, the pull step brings in the next clean labeled Ready pull request. When Final Review drops to one, the cascade fills the open slot from Ready with a pull request that does not have the `human-review` label, and it does not pre-merge that pull request into Staging. Never rebase or rework a pull request just to fill Staging. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. The tools prepare only one Ready pull request at a time. They do not run the full gate again on a pull request that is already in Staging. After a merge to main, including a Final Review merge by the manager agent, they put the new main onto the staging server promptly, and they re-update the pull requests in Staging and in Human Review against the new main so they stay ready to merge cleanly. A pull request that conflicts goes to In Progress with a merge-main relay. See [After a merge to main](review.md#after-a-merge-to-main).

## The global lock

Gate checks, promotions from Staging into Human Review, and merges into the staging branch share one global lock. Only one of these operations runs at a time. This is true for every caller: the event hook, the `swarm-promoted` poll, and any helper agent. See [The pull into Staging](review.md#the-pull-into-staging).

The lock file is `~/.cache/swarm-serial.lock`. The just-in-time cascade holds this lock for the whole run. A caller that finds the lock busy queues a rerun. The process that holds the lock drains every queued rerun before it exits.

Gate operations skip draft pull requests and pull requests that are still in Ready and have not been pulled. The lock does not stop the manager agent from a merge to main from Final Review, or the human from a merge to main from Human Review.

## API budget

The tools use the bot app token first, so they draw on the bot app's own API quota. They fall back to the human account only when the app quota fails. Each fallback is written to the log.

Comments that must come from a human still go out as the human account. The usual case is a review request. The automated reviewer ignores requests from the bot app.

If the API quota is exhausted, the tools read the reset time and wait for that time. They do not fail in the middle of a run.

## Board option ids

Tools match board columns by option id, not by name. A rename of a column does not change the id, so no card loses its status. Staging keeps the option id that Pending had. See [Board states that the tools use](#board-states-that-the-tools-use).

## The tools

### hr-gate

`hr-gate` checks the gate conditions on the current head of a pull request. Those conditions are the quality bar at Staging entry, before a pull request can move to Human Review. They are in [The gate at Staging entry](review.md#the-gate-at-staging-entry). In apply mode it is the only path that may move a card into Staging after a successful pull. It runs the full checks one time, at Staging entry. A promotion from Staging into Human Review does not run it again. That promotion uses only the cheap check (see [swarm-promoted](#swarm-promoted)).

With no flag, it only checks and prints a table. `--apply N` takes the lock, checks pull request `N`, and moves the card when the conditions pass. `--sweep` checks that open pull requests still merge. `--sweep --demote` also moves pull requests that no longer merge out of Final Review, Human Review, or Staging. After a merge to main, prefer the main merge check of `swarm-promoted`, which does not run the full gate. `--apply` skips draft pull requests.

### swarm-promoted

`swarm-promoted` is a daemon that refills Final Review and Human Review in seconds, with no LLM in the path. A merge webhook wakes it, and it also polls. It does these things under the shared lock:

- When Final Review or Human Review has a free slot, it promotes eligible Staging pull requests with only the cheap check in [Promotion from Staging](review.md#promotion-from-staging). A pull request with the `human-review` label takes a Human Review slot. Every other pull request takes a Final Review slot. The fast-track pull request goes first in the matching column. It reads the board again after each move, and it continues until both review columns are full.
- When main moves, it checks only that each Staging pull request still merges with main, with a local `git merge-tree` cached per main and head SHA. A pull request that conflicts goes to In Progress with a merge-main relay. See [After a merge to main](review.md#after-a-merge-to-main).
- It runs the gate requests that other callers queued when they found the lock busy.

### swarm-advance

`~/bin/swarm-advance --cascade` is the just-in-time cascade command. It takes the shared lock and, in one serial run, promotes the first eligible Staging pull request into Human Review with the cheap check when a Human Review slot is open, fills an open Final Review slot from Ready without pre-merging into Staging, pulls the next clean labeled Ready pull request while fewer than two such pull requests are in Staging, and starts the next new-work coding agent when fewer than 3 new-work agents are running and an Active issue has no pull request yet. The expensive steps happen only at pull time. It never rebases or reworks a pull request just to fill Staging. If the lock is busy, it queues a rerun. The process that holds the lock drains that rerun before it exits. See [The just-in-time cascade](review.md#the-just-in-time-cascade).

### pending-promote

`pending-promote` is the older promote command and the pull step. The column it reads is Staging, also when a command name still says Pending. Prefer `~/bin/swarm-advance --cascade` for an event that frees a slot.

With no flag, or with a dry-run flag, it only shows the plan. `--apply` takes the lock and does the work. If Human Review has an open slot, it moves the first eligible Staging card into Human Review through `hr-gate --apply`, which is a full gate. The rule needs only the cheap check at this step, so prefer `swarm-promoted` for a promotion. If a Final Review slot is open, fill it from Ready and do not pre-merge that pull request into Staging. If fewer than two human-review pull requests are in Staging, it runs the pull step for the next clean labeled Ready pull request. If the human rejected a base pull request, it moves each stacked pull request back to In Progress. It also resets those branches.

### active-gate

`active-gate` checks the Active column. Each card there must be an open issue that is assigned on the Project 4 card or as the assignee, that does not have the `work2` label, and that has exactly one open linked pull request in a flow column. It does not require a `swarm` label. In demote mode it moves failing cards, for example a closed issue to Done, or a `work2` issue back to Inbox. In promote mode it adds missing swarm issues that do have a pull request and that do not have the `work2` label.

### flow-status

`flow-status` does not change the board. It prints a report of the flow rules. The report says whether Final Review and Human Review each hold two pull requests, when prepared pull requests for those columns are available, and whether Staging holds two pull requests with the `human-review` label. It also shows the active fast-track card, if there is one, and how long that card has been on fast track. The report ends in `OK` or `VIOLATED`.

### ci-last-check

`ci-last-check` asks whether every CI check on one commit has finished. It does not change anything. The event hook runs it when a CI event arrives, before it makes more API calls for that head.

### The bot app command-line tool

The bot app has a command-line tool, `minbot`. Actions that this tool writes show as the bot app, not as a person. It is a dry run unless `--apply` is given. It checks its identity before every write. Callers do not see the token.

The tool can comment, post evidence, and submit a review. It can add or remove a label, mark a pull request as a draft or as ready, and create an issue. It can list, reply to, or resolve review threads. It can also add a card to a board and set the status of a card. API reads can go through this tool so that they use the bot app quota.
