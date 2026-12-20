# Tooling

This page describes the tools that run the workflow on the coordinator host. The rules for the loop and the gate at Staging entry live in [workflow.md](workflow.md) and [review.md](review.md). The text of the method lives in this repository. The tools live in the [swarm tools repository](https://github.com/tangentcode/tangentswarm). Local settings and credentials stay outside every public repository.

## Board states that the tools use

The tools run the loop and the gate in [workflow.md](workflow.md) and [review.md](review.md). They use these board columns:

- **Auto Review** holds the finished pull requests that wait for the Staging place. The automated review of the current head is clean, a MinBot pass comment names the head, and the post-check passed. A pull request that used 10 Codex rounds without a clean pass goes to Needs Input. See [Round limit](review.md#round-limit). Its worker session was parked when the card left In Progress. Its tmux window, saved session, branch, and worktree stay, so a reserved slot can revive the agent with feedback. See [Park a worker session](workflow.md#park-a-worker-session).
- **Staging** holds zero or one pull request: the one that the swarm is now putting on staging. In it, the tools run the tests on the head, merge the pull request into pre-staging, run the smoke test, redeploy staging, and run the gate. Then the card goes to Human Review or Ready. See [The Staging place](workflow.md#the-staging-place). This column was formerly named Pending. The option id did not change, so no card lost its status. Commands that say "Pending" in their names act on this column. Tools match columns by option id, not by name.
- **Human Review** holds the staged pull requests that have the `human-review` label and wait on the human. It has no cap. The human approves one by moving its card to Ready. The tools never make that move for a pull request that has the label. The tools must also never move an issue with the `human-review` label out of Triage. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).
- **Ready** holds the staged pull requests that wait on the manager agent of the board. The manager agent reviews them on staging and merges them to main. Entering Ready wakes the manager agent. At most one pull request without the `human-review` label is in Staging or Ready at a time.

The staging server must always reflect current main plus the pull requests in Human Review and in Ready, and the pull request in the Staging place. Every merge to main, including a merge by the manager agent from Ready, must get onto the staging server promptly. After each of those merges, the pull requests in Human Review are re-updated against the new main so they stay ready to merge cleanly. The tools build the next staging in pre-staging, smoke-test it, and redeploy staging fast. They never take staging down. See [Pre-staging and the staging redeploy](review.md#pre-staging-and-the-staging-redeploy).

This is the flow from 2026-12-05. The tools are changed by [tangentswarm #210](https://github.com/tangentcode/tangentswarm/issues/210) (the columns and the routing), [#211](https://github.com/tangentcode/tangentswarm/issues/211) (the Staging place and the AI path), [#209](https://github.com/tangentcode/tangentswarm/issues/209) (pre-staging), and [#208](https://github.com/tangentcode/tangentswarm/issues/208) (the Ready wake) and [#212](https://github.com/tangentcode/tangentswarm/issues/212) (the merge from Ready). Until those land, a command in [The tools](#the-tools) can still do the older thing that its description names.

## What starts the tools

Three triggers start the tools: a GitHub event, a board-move event, and a short poll by `swarm-promoted`.

### GitHub events

An event hook on the coordinator host receives events from the forge. Those events include a pull request that opens or is marked ready, and a push to a pull request. They also include a review, a CI run that finishes, and a merge to main.

The hook starts the matching tool for that event. It does not start a full coordinator run for every event. Before it makes any API call, it skips draft pull requests. It also skips pull requests that wait in Auto Review for the Staging place. It ignores repeated CI events for the same head. It uses a saved copy of the board when it can.

### The board-move trigger

A move of a project card is a signal. It can mean that the human approved a change by moving it to Ready, that the human rejected a change, or that a question was answered. When a worker's card leaves In Progress, that same board event parks the worker session at once. See [Park a worker session](workflow.md#park-a-worker-session). The primary trigger is a webhook for project item events. That webhook runs `~/bin/swarm-advance --cascade` at once, so the next pull request can enter the Staging place in seconds, and the rest of the chain can refill in the same run. A slow poll every few minutes is only a backup, in case an event is missed.

### The poll and other backups

`swarm-promoted` is the refill daemon. A merge or board-move webhook wakes it, and it also polls, so a missed event still refills the Staging place. On a pass, if the Staging place is free and a clean pull request waits in Auto Review, or if main moved, it runs the same cascade as `~/bin/swarm-advance --cascade`. The pane watcher checks worker sessions about once a minute. The sanity check runs at startup, on board-change events, and about once an hour.

The older `swarm-tick` command is not the backstop. [tangentswarm #165](https://github.com/tangentcode/tangentswarm/issues/165) reports that it is no longer scheduled. This page does not claim what is on the live crontab, which was not checked for this edit.

The launcher opens a draft pull request only when its worker can start, and it checks that the worker started. A draft with no live worker and no parked session does not sit in In Progress. A parked session that can be resumed counts as a live worker for stall and sanity checks. See [Park a worker session](workflow.md#park-a-worker-session).

## Who the tools wake

When a card enters Ready, the swarm wakes the manager agent of that board with a plain HTTP call to the agent's webhook. It is not an AI step. The call carries the repository, the pull request number, and the head SHA. Nothing runs while the column is quiet. A card enters Ready in two ways: the swarm moves a pull request without the `human-review` label there after Staging, or the human moves a `human-review` pull request there from Human Review. The second way runs no script of ours, so the trigger is a `projects_v2_item` webhook event whose Status field changed to Ready, not only the `hr-gate` script. The helper (`~/bin/final-review-notify`) must be safe to repeat for the same pull request and head. Entering Human Review wakes nobody. As a safety net, the deterministic stall sweep re-wakes the manager agent for any card that has sat for more than 30 minutes in Ready with no merge and no send-back.

This rule is from 2026-12-05, and the 2026-12-05 staging-first flow moved the trigger from Final Review to Ready. The code is [tangentswarm #208](https://github.com/tangentcode/tangentswarm/issues/208), rewritten for Ready. It replaces the Final Review wake in [#191](https://github.com/tangentcode/tangentswarm/issues/191). The merge side is [#212](https://github.com/tangentcode/tangentswarm/issues/212). The stall sweep is [tangentswarm #200](https://github.com/tangentcode/tangentswarm/issues/200). On that day, platform #696 and #728 sat unreviewed in Human Review because nothing woke the manager agent.

On Project 6 (the methodology and tangentswarm repositories), the tools also wake MethBot, the manager agent for that board, for four kinds of event:

- `done`: a worker finished a pull request
- `needs-input`: a worker asked a question only the human can answer
- `exception`: a launch or merge cleanup step failed
- `pull`: Backlog issues were queued so a worker can start

These are the `METHBOT_KINDS` in the swarm tools. Other alerts go to swarmbot.

## Relays to a passed pull request

When the tools relay a request to a worker whose pull request already has a clean Codex pass, the relay tells the worker not to add new features to that pull request. A new feature goes into a follow-up issue, which the coordinator files, and a new pull request. Fixes for review findings still go on the passed pull request. See [New feature requests after a clean review](workflow.md#new-feature-requests-after-a-clean-review). The code is [tangentswarm #179](https://github.com/tangentcode/tangentswarm/issues/179).

## The Staging step

This is the step that puts one pull request on staging. The expensive steps happen only here. See [The Staging place](workflow.md#the-staging-place) for the rule.

When the Staging place is free, one worker takes the next clean pull request in the queue in Auto Review. A pull request without the `human-review` label is taken only when no other pull request without that label is in Staging or in Ready. The queue order is: the one active fast-track pull request first, then milestone, then the lowest pull request number. See [Fast track](review.md#fast-track). Only one pull request is prepared at a time.

1. Move the card to Staging. Merge main into the pull request if that is needed. The coding agent of that pull request makes any code fixes.
2. Run the Linux test workflows on the head, and judge them by the recorded head SHA.
3. Merge the pull request into pre-staging, on top of main, the Human Review pull requests, and the Ready pull requests. Refuse this merge on a conflict or on conflict markers. If it refuses, the card goes to In Progress, and the worker makes the next version branch.
4. Run the smoke test. If it fails, the card goes to In Progress with the failure, and pre-staging is built again without the pull request.
5. Redeploy staging from the pre-staging that passed, as a fast swap, and confirm the served `.deploy-sha`. For a change that cannot go to the staging environment, the check that the pull request names replaces the deploy conditions. See [Pull requests that do not target main](workflow.md#pull-requests-that-do-not-target-main).
6. Confirm that CI is green on this head, and that the pull request body is complete.
7. Run the gate at Staging entry with `hr-gate --apply`. If the gate passes, the card goes to Human Review (with the `human-review` label) or to Ready. If the gate fails because staging lacks configuration, credentials, or a required service, the tools change the pull request to a draft. They move the card to Needs Input. The comment names what is missing and who must supply it. For other gate failures, build the previous staging in pre-staging again without the pull request, and deploy it. Then the card goes back to In Progress with the reason, and the worker takes the next pull request. A gate that fails only on the screenshots (condition 7a) is a wait, not a failure. See [Screenshot waits](review.md#screenshot-waits).

When a card leaves Ready or Human Review, or when main moves, `~/bin/swarm-advance --cascade` runs the whole cascade under the shared lock. See [The cascade](review.md#the-cascade). The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. The tools prepare only one pull request at a time. They do not run the full gate again on a pull request that is already in Human Review or in Ready. After a merge to main, the tools check only that each Human Review pull request still merges with main, and they send a merge-main relay only to the pull requests that conflict.

## The global lock

Staging steps and staging rebuilds share one global lock. Only one of these operations runs at a time. This is true for every caller: the event hook, the `swarm-promoted` poll, and any helper agent. See [The Staging step](review.md#the-staging-step).

The lock file is `~/.cache/swarm-serial.lock`. The cascade holds this lock for the whole run. A caller that finds the lock busy queues a rerun. The process that holds the lock drains every queued rerun before it exits.

Gate operations skip draft pull requests and pull requests that still wait in Auto Review. The lock does not stop the manager agent from a merge to main from Ready.

## API budget

The tools use the bot app token first, so they draw on the bot app's own API quota. They fall back to the human account only when the app quota fails. Each fallback is written to the log.

Comments that must come from a human still go out as the human account. The usual case is a review request. The automated reviewer ignores requests from the bot app.

If the API quota is exhausted, the tools read the reset time and wait for that time. They do not fail in the middle of a run.

## Swarm-triggered local deploys

A repository can deploy on its own host after each merge into main. The swarm starts a plain local systemd unit on the coordinator host. No GitHub Actions workflow runs, so the deploy costs no Actions credits. No model is called, so it costs no AI tokens. Use this path instead of a GitHub Actions deploy workflow. The code is [tangentswarm #689](https://github.com/tangentcode/tangentswarm/issues/689).

### How a repository opts in

A repository opts in with one entry in the `[deploy_on_merge]` table of the swarm config (`config.toml`). A repository with no entry starts nothing. This is the default.

```toml
[deploy_on_merge]
"OWNER/REPO" = { unit = "REPO-deploy.service", scope = "user" }
```

- `unit` (required): the systemd unit to start.
- `scope`: `user` (the default) runs `systemctl --user start --no-block UNIT`. `system` runs `sudo -n /usr/bin/systemctl start --no-block UNIT`. A `system` unit needs a narrow sudoers line for exactly that command.
- `branch` (default `main`): the branch whose merges deploy. A merge into another branch is ignored.
- `remote` (default `https://github.com/OWNER/REPO.git`): the remote that the reconcile pass reads with `git ls-remote`.
- `deploy_sha` (optional): the path of the `.deploy-sha` file that the host serves.

The repository does not need to be on a board, but its webhook must reach swarm-webhook. The long-running services read the config only when they start, so restart them after a change. `swarm-repo-deploy config` shows the entries that the swarm parsed.

### The merge trigger

1. swarm-webhook gets a merged pull request into the configured branch. It starts the unit with `--no-block`.
2. A sha that was started for the repository is not started again. A merge event that is older (`merged_at`) than the newest started merge of the repository is ignored.
3. A failed start records no success, so the next event or the next pass tries again.
4. A start is only queued, so it stays pending until its outcome is confirmed. With `deploy_sha`, the host must serve the sha. With no `deploy_sha`, `systemctl show` must say that the last run of the unit began after the start and has `Result=success`. A failed run is started again, at most `SWARM_REPO_DEPLOY_TRIES` (default 3) times for one head. Then one `gave-up` row is logged, and the repository waits for a new head.
5. swarm-promoted runs a reconcile pass every `SWARM_DEPLOY_PASS_EVERY` seconds. It reads the branch head with `git ls-remote`, and it starts the unit for a head that was never started. With `deploy_sha`, it starts the unit while the served sha is not the head. So a missed webhook still deploys.

One lock serializes the read, the start, and the write of the state. The state is `repo-deploy.json` and the log is `repo-deploy.log`, in the deploy state dir, keyed by owner/repo and sha. `swarm-repo-deploy log` shows the last rows.

### The host unit contract

The unit must be idempotent. The swarm can start it twice for one head, for example from the webhook and from the reconcile pass. The unit compares its `.deploy-sha` with `origin/<branch>`. If they are the same, it does nothing. If not, it builds, swaps an atomic symlink, and then writes the new `.deploy-sha`. The unit exits with a status other than 0 when the deploy failed, so the swarm tries again.

## Board option ids

Tools match board columns by option id, not by name. A rename of a column does not change the id, so no card loses its status. Staging keeps the option id that Pending had. See [Board states that the tools use](#board-states-that-the-tools-use).

## Attach an image with no browser

An agent can put an image into an issue, a pull request body, or a comment with no browser. There are two methods. The gate at Staging entry accepts only the URLs that these two methods give (see [hr-gate](#hr-gate)). It fails a relative file name such as `![x](shot.png)`, and it fails a URL from an outside image host.

### Preferred: the GitHub attachment upload

Upload the file to GitHub with `curl` and the token of `gh`. This is the same upload that GitHub does when a person drags an image into a comment box.

```sh
ID=$(gh api repos/<owner>/<repo> --jq .id)
URL=$(curl -s -X POST "https://uploads.github.com/user-attachments/assets?name=shot.png&content_type=image/png&repository_id=$ID" \
  -H "Authorization: Bearer $(gh auth token)" -H "Content-Type: image/png" --data-binary @shot.png | jq -r .url)
```

- The result is a URL of the form `https://github.com/user-attachments/assets/<uuid>`. Put it in the text as `![alt text](URL)`.
- If the file is not a PNG, change the name and the content type in the two places.
- On a private repository, only a signed-in reader who has access to the repository can see the image.
- The image is not in the git history. The human owner does not want screenshots to fill the repository, so use this method first.
- If `URL` is empty or `null`, the upload failed. Run the `curl` command without `jq` and read the error. Do not put an empty link in the text.

### Also accepted: the swarm-shots branch

Push the image to the `swarm-shots` branch of the repository of the pull request. Use git plumbing commands with a temporary index. Then the working tree, the index, and the current branch do not change.

```sh
git fetch origin swarm-shots
BLOB=$(git hash-object -w shot.png)
export GIT_INDEX_FILE=$(mktemp -u)
git read-tree FETCH_HEAD
git update-index --add --cacheinfo 100644,$BLOB,pr-<number>/shot.png
COMMIT=$(git commit-tree $(git write-tree) -p FETCH_HEAD -m "Add a screenshot for pull request <number>")
rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
git push origin $COMMIT:refs/heads/swarm-shots
```

- Put the image in the text as `![alt text](https://github.com/<owner>/<repo>/blob/swarm-shots/pr-<number>/shot.png?raw=true)`.
- The gate also checks that the file is on the `swarm-shots` branch. Push before you edit the text.
- If the repository has no `swarm-shots` branch yet, do not run `git fetch` and `git read-tree`, and do not give `-p FETCH_HEAD`. The push then makes the branch.
- If the push fails because another agent pushed first, run the commands again from `git fetch`. Do not force the push.
- Do not merge `swarm-shots` into another branch. It holds only images.

### In the AGENTS.md of a repository

The `AGENTS.md` of each repository links to this section. It does not repeat the commands. Then there is one place to correct.

## The tools

The descriptions of the commands below are the state before the staging-first flow of 2026-12-05. They name Final Review, the two-slot Human Review, and the cheap check, which the rules no longer have. The tickets in [Board states that the tools use](#board-states-that-the-tools-use) bring the commands into line with the rules. Where a description and a rule differ, the rule wins.

### hr-gate

`hr-gate` checks the gate conditions on the current head of a pull request. Those conditions are the quality bar at Staging entry, before a pull request can move to Human Review. They are in [The gate at Staging entry](review.md#the-gate-at-staging-entry). In apply mode it is the only path that may move a card into Staging after a successful pull. It runs the full checks one time, at Staging entry. A promotion from Staging into Human Review does not run it again. That promotion uses only the cheap check (see [swarm-promoted](#swarm-promoted)).

With no flag, it only checks and prints a table. `--apply N` takes the lock, checks pull request `N`, and moves the card when the conditions pass. `--sweep` checks that open pull requests still merge. `--sweep --demote` also moves pull requests that no longer merge out of Final Review, Human Review, or Staging. After a merge to main, prefer the main merge check of `swarm-promoted`, which does not run the full gate. `--apply` skips draft pull requests.

### swarm-promoted

`swarm-promoted` is a daemon that refills Final Review and Human Review in seconds, with no LLM in the path. A merge webhook wakes it, and it also polls. It does these things under the shared lock:

- When Final Review or Human Review has a free slot, it promotes eligible Staging pull requests with only the cheap check that the older rules had. A pull request with the `human-review` label takes a Human Review slot. Every other pull request takes a Final Review slot. The fast-track pull request goes first in the matching column. It reads the board again after each move, and it continues until both review columns are full.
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
