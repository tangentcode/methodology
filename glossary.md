# Glossary

**Active.** The column for open issue cards that are assigned to the swarm. Each one does not have the `work2` label, and each one has exactly one open linked pull request in a flow column (In Progress, Auto Review, Needs Input, Ready, Staging, Final Review, or Human Review). The number of cards in Active equals the number of pull requests in those flow columns that belong to issues without the `work2` label. A pull request of a `work2` issue still moves through the flow columns, but it does not count in that total. A pull request in a flow column belongs to exactly one Active issue. If one pull request fixes more than one issue, only one of those issues is in Active. An Active issue has only one pull request in a flow column at a time. If a follow-up must run at the same time as the first change, make the follow-up a separate issue. A move of an issue to this column, with no comment, is sufficient approval to start its worker.

**Automated reviewer.** A code review service. It reads a pull request and writes findings with priorities.

**Backlog.** The column for issues that have an approved plan and that no pull request has started yet. Issues set the scope. Pull requests move the work through the other columns.

**Board.** The project tracker. It has one card for each issue or pull request, in columns.

**Brief.** The written instructions of the manager agent to a worker for one change. A change is a full issue or a named part of one.

**Cheap check.** The only check when a Staging pull request moves to Human Review. The head did not change since the gate, the pull request still merges with main and with each Human Review pull request, and no person commented after the gate, except comments that the coordinator cleared. The full gate does not run again. See [Promotion from Staging](review.md#promotion-from-staging).

**CI column.** The board column between Auto Review and Ready that holds zero or one pull request while its tests run. The coordinator starts the tests there with a manual run on the branch of the pull request. It judges those manual workflow runs by the recorded head SHA, not the pull request check list, and it ignores a later skipped pull-request run on the same head. Green sends the card to Ready. Red sends it to In Progress. A new head sends it back to Auto Review. It replaces the `run-ci` label. See [The CI column](workflow.md#the-ci-column).

**Claude cap.** The maximum number of live Claude agent processes that the start tools allow on the shared build machine. An agent counts only while its process runs. An agent that exited with `/exit` does not count (see Parked worker).

**Coordinator bot.** The agent that runs the pull request loop. It sends Triage comments to the manager agent, steers workers, checks changes, and moves cards. It does not approve or merge pull requests to main. That is the work of the manager agent in Final Review, or of the human in Human Review.

**Discuss.** The column for issues that need careful thought or a conversation. They wait here so that simple Triage items move first. The human writes comments on the issue. The agent then writes the issue body again to agree with the answers. This continues until the issue is ready for Backlog or Active. No worker starts on a Discuss item. The coordinator does not count it as waiting on the human. Agents do not move the card forward themselves.

**Draft.** A pull request that is not ready for review. Changes in In Progress are drafts.

**Fast track.** A maintainer mark, the `fast-track` label, that moves one ticket to the front of every queue. Several tickets may carry the label at the same time, but only one of them runs through the fast track at a time. The next labeled ticket starts when the current one enters Final Review or Human Review, or when the current one leaves the fast track before that, because it is canceled or the maintainer removes the label. Fast track changes the order of work. It does not change the quality bar. The ticket must pass every gate. A fast-track pull request with the `human-review` label takes the first Staging slot, even when the pull requests behind it must be restacked. A fast-track pull request headed for Final Review goes to the front of Ready for Final Review and is not pre-merged into Staging. It does not stop a pull that is already running. It waits for the shared lock. It does not push a pull request out of Final Review or Human Review. See [Fast track](review.md#fast-track).

**Final Review.** The column for finished pull requests that wait on the manager agent of the board to approve them and merge them to main. This is the default path from Ready. Those pull requests do not go through Staging and are not pre-merged into the staging branch. The manager agent may put one on staging when it needs to check something, then merges it itself. The column holds exactly two pull requests whenever two prepared pull requests without the `human-review` label are available, and never more than two. The two pull requests in this column must never conflict with each other, with main, or with a pull request in Human Review. A pull request with the `human-review` label does not enter this column. See [Final Review and Human Review](review.md#final-review-and-human-review).

**Finding.** A defect that a reviewer reports. You must fix a P1. You must fix a P2 before Final Review or Human Review.

**Gate.** The conditions that a pull request must meet before it enters Staging. Automation and people check each condition on the current head, during the pull step, one pull request at a time. The full gate runs one time, at Staging entry, for pull requests on the way to Human Review. A later move from Staging to Human Review is a card move after the cheap check. After a merge to main, including a Final Review merge by the manager agent, the new main goes onto the staging server promptly, and the pull requests in Staging and in Human Review are re-updated against that main so they stay ready to merge cleanly. See [Promotion from Staging](review.md#promotion-from-staging) and [After a merge to main](review.md#after-a-merge-to-main). A gate check, a promotion from Staging, and a merge into the staging branch share one lock, `~/.cache/swarm-serial.lock`, so only one of them runs at a time. The just-in-time cascade holds that lock for the whole run. A second caller queues a rerun, and the process that holds the lock drains every queued rerun before it exits. Gate operations skip draft pull requests and pull requests that are still in Ready. See [The just-in-time cascade](review.md#the-just-in-time-cascade).


**Head.** The latest commit on the branch of a pull request. Checks apply only to the current head.

**Human owner.** The person who decides the Triage issues that need real input (product direction, spending money, or a security trade-off), reviews changes in Human Review, merges those changes to main, and deploys to production.

**Human Review.** The column for finished pull requests that wait on the human to test them and merge them to main. Only a pull request with the `human-review` label enters this column. It holds exactly two pull requests whenever two prepared pull requests with that label are available, and never more than two. Staging exists only to keep two more of those pull requests ready, so the human never has to wait. The two pull requests in this column must never conflict with each other, with main, or with a pull request in Final Review. The next card comes from Staging, as a card move after the cheap check, in seconds after a slot opens. After a merge to main, these pull requests are re-updated against the new main so they stay ready to merge cleanly. Human Review and Final Review have separate slots, so work in one column does not block the other. When it holds only one pull request, the first eligible Staging pull request can go in as a stacked pull request if it depends on that one.

**human-review.** A maintainer mark, the `human-review` label, that sends a ticket to Human Review instead of Final Review. It works like `fast-track`: the maintainer adds it to the issue, and the tools copy it onto the pull request. A pull request with this label is gated on the human. Only the human approves it and merges it to main. Bots must not invent this label. They may copy it from the issue onto its pull request. See [Final Review and Human Review](review.md#final-review-and-human-review).

**Inbox.** The column for items that are out of the flow for now, and, after launch, for new tickets from customers. Issues with the `work2` label stay here, even when they have a linked pull request.

**Incident report.** An issue on the board that tracks this methodology. It records one failure of the swarm: what happened, why, the fix, and the prevention. Automation opens most reports, and the coordinator diagnoses each one. See [Incident reports](workflow.md#incident-reports).

**Independent pull request.** A pull request that merges cleanly onto main, has no unmerged commits of another Final Review or Human Review pull request, and merges cleanly together with each Final Review and Human Review pull request. The manager agent or the human can merge or reject it with no effect on the others.

**Issue title.** A short headline for an issue. A feature request title says what the thing should do, and uses "should". A plain present-tense title, such as "X does Y", is a bug report: it occurs now, and we do not want it. A title must read as a plain sentence. Keep the articles. Quote each literal word that the title discusses. A reader must be able to parse the title without reading the body.

**Issue type.** A GitHub type on each issue: Feature, Bug, or Task.

**Main.** The production branch. The manager agent may merge a Final Review pull request into it. Only the human merges a Human Review pull request into it.

**Manager agent.** The AI agent assigned to run one board or product. This role was previously called owner bot. It owns the product decisions for its board. It triages the board: it approves issues into Backlog, merges duplicates, and closes issues that are not worth doing, without asking the human. It also writes briefs and questions on Triage issues that need a decision of the human. It also approves pull requests in Final Review and merges them to main. Each board has one manager agent. For example, MethBot is the manager agent for the methodology board (Project 6), and minbot is the manager agent for the platform board. This is not the coordinator bot, which runs the pull request loop and must not merge to main.

**Mockup.** A picture or sketch in a Triage issue that shows how the change should look or work. Whoever writes the issue adds it, whenever that is possible. The usual form is a heading, a PNG or a mermaid or text sketch, and a short caption that starts "Mockup, not staging." See [Triage](workflow.md#triage).

**Needs Input.** The column for draft pull requests where a human must answer a question from the worker or the coordinator.

**Neighboring cases.** Other examples of the same class of defect as a finding.

**Ops agent.** The only agent that can make root-level changes on shared machines.

**Owner bot.** The former name of the manager agent. See [Manager agent](#manager-agent).

**Parked worker.** A worker agent that was closed with `/exit` because it was idle: its pull request is in Auto Review, Needs Input, Ready, Staging, Final Review, or Human Review, or it has no work. Its tmux window, shell, saved session, branch, and worktree stay. It does not count toward the Claude cap. It is resumed later in the same window with `claude --resume <session>` or `claude --continue`. Nobody kills the window or its processes to park a worker. See [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit). This is not the Parked column, which holds pull requests that we decided not to merge yet.

**Pending.** The former name of the Staging column. The board option id did not change when the column was renamed. Cards kept their status. Tools must match the option id, not the name. See [Staging](#staging).

**Preview site.** A staging-like site of the real app, separate from the staging environment. It mirrors the staging branch and has its own data. Before a pull request that a person can see enters Ready, the swarm deploys it there, one pull request at a time, checks that the feature works, and takes the screenshots for Final Review or Human Review. Then the site resets to the staging branch. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app).

**Pull request title.** A short headline that completes the sentence "Merging this pull request will ...". It starts with a verb in the imperative.

**Ready.** The column for finished pull requests that wait to be pulled into Staging, if they have the `human-review` label, or into Final Review, if they do not. It sits on the board between Needs Input and Staging. It is the buffer of finished work, because a merge is easier than a first implementation. The worker is done, the automated review is clean, and the post-check of the coordinator passed on the head. A MinBot pass comment names the exact head. If a person can see the change, the preview check passed, and its screenshots are in the pull request. The pull request is not merged into the staging branch, not deployed, and not gated. The one exception is a pull in a [screenshot wait](review.md#screenshot-waits). It is not on the staging environment. The coding agent was closed with `/exit`, but its tmux window, saved session, branch, and worktree stay (see Parked worker). Agents work Active issues until their pull requests are in Ready. See [Coding agent slots](review.md#coding-agent-slots). The active fast-track pull request waits first, when it is in Ready. Then pull requests wait by milestone, then by fewest conflicts with the current stack, then by age. See [Just-in-time review flow](review.md#just-in-time-review-flow) and [Fast track](review.md#fast-track).

**Ready for review.** A pull request that is marked for review, not a draft. When a card moves to Auto Review, its pull request becomes ready for review.

**Root-cause rule.** Fix the cause of a finding, write a list of its neighboring cases, and test each one.

**Round.** One automated review of the current head. There is a maximum of 10 rounds. After 10 rounds without a clean Codex pass, the pull request goes to Needs Input. See [Round limit](review.md#round-limit).

**Stacked pull request.** A pull request whose head also has the changes of a base pull request that is in Final Review or in Human Review. Its body starts with a banner that names the base. Each of Final Review and Human Review holds a maximum of one stacked pull request. If the manager agent or the human rejects the base, the coordinator resets the stacked pull request to its plain branch before anyone can merge it.

**Staging.** The board column, formerly named Pending, that exists only to keep two pull requests ready for Human Review, so the human never has to wait. The cascade pulls a Ready pull request with the `human-review` label into Staging when fewer than two such pull requests are already in Staging. Clean means it merges, by `git merge-tree`, with main, the staging branch (`work`), and every Human Review and Staging pull request. The tools cache a conflict map per head SHA. Pull requests headed for Final Review do not enter this column and are not pre-merged into the staging branch. The manager agent may put a Final Review pull request on staging when it needs to check something, then merges it itself. Each Staging pull request is already merged into the staging branch, deployed, verified, and gated. The expensive steps (the work merge, the redeploy, and the gate) happen only at pull time. Never rebase or rework a pull request just to fill Staging. The first eligible Staging pull request goes into Human Review immediately when a slot opens, after only the cheap check. The staging server must always reflect current main plus the pull requests in Staging and in Human Review. Every merge to main, including a Final Review merge by the manager agent, must get onto the staging server promptly. After each of those merges, the pull requests in Staging and in Human Review are re-updated against the new main so they stay ready to merge cleanly.

**Staging environment.** A test environment that the staging branch feeds. The staging branch is an integration branch. It is never merged into main. It must always reflect current main plus the pull requests in the Staging column and in Human Review. Every merge to main, including a Final Review merge by the manager agent, must get onto this server promptly. Pull requests headed for Final Review are not pre-merged here. The manager agent may put one here when it needs to check something. Thus the commit that the staging environment serves is usually a merge that contains the head of a pull request, not the head itself.

**Swarm assignment.** An issue is assigned to the swarm when it is on the Project 4 card or has the swarm assignee. The `swarm` label is retired. Do not add it. An issue in Active must be assigned in this way. It must also have exactly one open linked pull request in a flow column, and it must not have the `work2` label.

**Triage.** The column where new open issues arrive. The manager agent of the board triages them: it moves each sensible issue to Backlog, merges duplicates, and closes issues that are not worth doing. An issue stays in Triage only when it needs real input from the human (product direction, spending money, or a security trade-off), and it carries a one-line question. The human decides in a comment, or by a move of the issue to Active or to Backlog. Every board has this column, including the board that tracks this methodology. Finished pull requests that wait on the human stay in Human Review. Other finished pull requests that wait on a merge stay in Final Review. Draft pull requests that wait on an answer stay in Needs Input.

**work2.** A label that keeps an issue in Inbox, even when the issue has a linked pull request. The pull request of a `work2` issue still moves through the flow columns in the usual way, but it does not move the issue out of Inbox and it does not count in the Active total.

**Worker agent.** A coding agent in a terminal session. It owns one change. When it is idle, it is closed with `/exit` and its terminal session stays (see Parked worker).
