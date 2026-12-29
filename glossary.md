# Glossary

**Active.** The column for open issue cards that are assigned to the swarm. Each one does not have the `work2` label, and each one has exactly one open linked pull request in a flow column (In Progress, Auto Review, Needs Input, Staging, Human Review, or Ready). The number of cards in Active equals the number of pull requests in those flow columns that belong to issues without the `work2` label. A pull request that closes several Active issues counts once for each of them. A pull request of a `work2` issue still moves through the flow columns, but it does not count in that total. A pull request in a flow column belongs to exactly one Active issue, unless it meets a condition in [One pull request for several issues](workflow.md#one-pull-request-for-several-issues). Then all of the issues that it closes are in Active, except an issue with the `work2` label, which stays in Inbox. An Active issue has only one pull request in a flow column at a time. If a follow-up must run at the same time as the first change, make the follow-up a separate issue. A move of an issue to this column, with no comment, is sufficient approval to start its worker.

**Announcement.** The customer-facing text and picture of one story ticket: a headline, the benefit in plain words, and a mockup. The author of the issue writes it before the work starts. When the change reaches production, the mockup is replaced with a real screenshot, and the human confirms the post. Announcements live outside the board, in the announcement home of the team. See [Story tickets and headline-driven design](workflow.md#story-tickets-and-headline-driven-design).

**Automated reviewer.** A code review service. It reads a pull request and writes findings with priorities.

**Backlog.** The column for issues that have an approved plan and that no pull request has started yet. Issues set the scope. Pull requests move the work through the other columns.

**Blocked.** The column, formerly named Parked, for issues and pull requests that wait only on other tickets that did not land yet. Each card in it has a native "blocked by" relationship to each blocker and the `blocked` label. A blocked card never starts, and the merge gates skip it. When its last blocker lands, the unblock step removes the label and moves the card to Backlog (an issue) or to In Progress (a pull request). The old meaning of Parked ("we decided not to merge it yet") is retired. This is not a parked worker session. See [dependencies.md](dependencies.md).

**Blocked by.** The native GitHub relationship from a blocked issue or pull request to each of its blockers. It is the source of truth for dependencies. "Depends on" comments do not count. See [Record a dependency](dependencies.md#record-a-dependency).

**Board.** The project tracker. It has one card for each issue or pull request, in columns.

**Brief.** The written instructions of the manager agent to a worker for one change. A change is a full issue or a named part of one.

**Cheap check.** Retired on 2026-12-05. It was the only check when a Staging pull request moved to Human Review. A card now leaves Staging as soon as the Staging step passes, so no second check is needed. See [The Staging place](workflow.md#the-staging-place).

**CI column.** Retired on 2026-12-05. It was a board column between Auto Review and Ready that held zero or one pull request while its tests ran. The tests now run in the Staging place. The rules for judging the test runs (by the recorded head SHA, a skipped run is not a pass) did not change. See [The Staging place](workflow.md#the-staging-place).

**Claude cap.** The maximum number of live Claude agent processes that the start tools allow on the shared build machine. An agent counts only while its process runs. A parked worker session does not count. For stall and sanity checks, a parked session that can be resumed still counts as a live worker (see Parked worker).

**Coordinator bot.** The agent that runs the pull request loop. It sends Triage comments to the manager agent, steers workers, checks changes, and moves cards. It does not approve or merge pull requests to main. That is the work of the manager agent in Ready, after the human approved a Human Review pull request by moving its card.

**Discuss.** The column for issues that need careful thought or a conversation. They wait here so that simple Triage items move first. The human writes comments on the issue. The agent then writes the issue body again to agree with the answers. This continues until the issue is ready for Backlog or Active. No worker starts on a Discuss item. The coordinator does not count it as waiting on the human. Agents do not move the card forward themselves.

**Draft.** A pull request that is not ready for review. Changes in In Progress are drafts.

**Fast track.** A maintainer mark, the `fast-track` label, that moves one ticket to the front of every queue. Several tickets may carry the label at the same time, but only one of them runs through the fast track at a time. The next labeled ticket starts when the current one reaches Ready or Human Review, or when the current one leaves the fast track before that, because it is canceled or the maintainer removes the label. Across boards, a fast-track ticket on another board still comes after the tickets on the methodology board (Project 6). See [Stop the line](workflow.md#stop-the-line-the-methodology-board-comes-first). Fast track changes the order of work. It does not change the quality bar. The ticket must pass every gate. A fast-track pull request takes the next free Staging place, ahead of the other waiting pull requests. It does not stop a run that is already going. It waits for the shared lock. See [Fast track](review.md#fast-track).

**Final Review.** Retired on 2026-12-05. It was a column for finished pull requests that wait on the manager agent to approve them and merge them to main. Every such pull request now waits in Ready.

**Finding.** A defect that a reviewer reports. You must fix a P1. You must fix a P2 before the pull request goes to staging.

**Gate.** The conditions that a pull request must meet before its card leaves the Staging column. Automation and people check each condition on the current head, in the Staging place, one pull request at a time. The full gate runs one time, after the smoke test and the staging redeploy. A card then goes to Human Review or Ready as a card move. After a merge to main, the new main goes onto the staging server promptly, and the pull requests in Human Review are re-updated against that main so they stay ready to merge cleanly. See [After a merge to main](review.md#after-a-merge-to-main). A Staging step and a rebuild of staging share one lock, `~/.cache/swarm-serial.lock`, so only one of them runs at a time. The cascade holds that lock for the whole run. A second caller queues a rerun, and the process that holds the lock drains every queued rerun before it exits. Gate operations skip draft pull requests and pull requests that still wait in Auto Review. See [The cascade](review.md#the-cascade).


**Head.** The latest commit on the branch of a pull request. Checks apply only to the current head.

**Headline-driven design.** Also called press-release-driven design. Write the customer story of a user-facing feature first: the announcement, with the benefit in plain words and a mockup. Then build the feature. See [Story tickets and headline-driven design](workflow.md#story-tickets-and-headline-driven-design).

**Human owner.** The person who reviews the design of each `human-review` issue in Triage and moves it to Backlog, decides the Triage issues that need real input (product direction, spending money, or a security trade-off), tests the changes in Human Review on staging, approves them by moving their cards to Ready, and deploys to production. The human does not merge to main. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).

**Human Review.** The column, a gate before Ready, for finished pull requests with the `human-review` label that are already on the staging environment. They wait on the human to test them there. It has no cap and no slot count. The human approves a pull request by moving its card to Ready. He never presses merge. To reject one, he comments first, then moves the card to In Progress. Every pull request in this column merges cleanly with main and with every other pull request in this column. After a merge to main, these pull requests are re-updated against the new main so they stay ready to merge cleanly. See [Human Review and Ready](review.md#human-review-and-ready).

**human-review.** The `human-review` label. It marks two human checkpoints. Design: an issue with the label stays in Triage until the human reviews the design and moves it to Backlog. During that review the human may also remove the label. Implementation: a pull request that still has the label goes from Staging to Human Review, and the human approves it by moving its card to Ready. That move also removes the label from the pull request and from every issue it closes, so later commits go from Staging to Ready with no second stop in Human Review (tangentswarm#472). Then the manager agent merges it. Bots and swarm automation must never move a `human-review` issue out of Triage. The maintainer decides the tag. Normally the manager agent of the board adds it to the issue at triage time. If it adds the label, it leaves the issue in Triage for the design review. The tools then copy it from the issue onto the pull request, like `fast-track`. Most tickets do not have it, and those go through staging straight to Ready. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints) and [Human Review and Ready](review.md#human-review-and-ready).

**Inbox.** The column for items that are out of the flow for now, and, after launch, for new tickets from customers. Issues with the `work2` label stay here, even when they have a linked pull request.

**Incident report.** An issue on the board that tracks this methodology. It records one failure of the swarm: what happened, why, the fix, and the prevention. Automation opens most reports, and the coordinator diagnoses each one. See [Incident reports](workflow.md#incident-reports).

**Independent pull request.** A pull request that merges cleanly onto main, has no unmerged commits of another Human Review pull request, and merges cleanly together with each Human Review pull request. The manager agent or the human can approve or reject it with no effect on the others.

**Issue title.** A short headline for an issue. A feature request title says what the thing should do, and uses "should". A plain present-tense title, such as "X does Y", is a bug report: it occurs now, and we do not want it. A title must read as a plain sentence. Keep the articles. Quote each literal word that the title discusses. A reader must be able to parse the title without reading the body.

**Issue type.** A GitHub type on each issue: Feature, Bug, or Task.

**Main.** The production branch. The manager agent merges a Ready pull request into it. For a pull request with the `human-review` label, it does so only after the human moved the card to Ready.

**Manager agent.** The AI agent assigned to run one board or product. This role was previously called owner bot. It owns the product decisions for its board. It triages the board: it approves issues that do not have the `human-review` label into Backlog, merges duplicates, and closes issues that are not worth doing, without asking the human. It must not move a `human-review` issue out of Triage. It also writes briefs and questions on Triage issues that need a decision of the human. It also reviews pull requests in Ready on staging and merges them to main. The swarm wakes it with a plain HTTP call when a card enters Ready. Each board has one manager agent. For example, MethBot is the manager agent for the methodology board (Project 6), and minbot is the manager agent for the platform board. This is not the coordinator bot, which runs the pull request loop and must not merge to main.

**Merge hold.** A hold on a finished pull request that must not merge before another change lands. The pull request keeps its column, it does not enter Staging until its blockers are in Staging, Human Review, or Ready, or have merged, and it does not merge to main until its blockers merged. See [Start holds and merge holds](dependencies.md#start-holds-and-merge-holds).

**Mockup.** A picture or sketch in a Triage issue that shows how the change should look or work. Whoever writes the issue adds it, whenever that is possible. The usual form is a heading, a PNG or a mermaid or text sketch, and a short caption that starts "Mockup, not staging." See [Triage](workflow.md#triage).

**Needs Input.** The column for draft pull requests where a human must answer a question from the worker or the coordinator.

**Next-version branch.** A branch `<branch>-vN`, made by the worker of a pull request that does not merge cleanly into pre-staging with main, with the pull requests in Human Review, and with the pull requests in Ready. N is the next unused number. The branch starts from the merged state. See [Next-version branches](workflow.md#next-version-branches).

**Neighboring cases.** Other examples of the same class of defect as a finding.

**Ops agent.** The only agent that can make root-level changes on shared machines.

**Owner bot.** The former name of the manager agent. See [Manager agent](#manager-agent).

**Parked.** The former name of the Blocked column. Its old meaning, a hold on a draft that we decided not to merge yet, is retired. See [The Blocked column](dependencies.md#the-blocked-column).

**Parked worker** or **parked worker session.** A worker agent that was closed with `/exit` so that only its terminal session remains. The usual trigger is the board event: the card of its pull request leaves In Progress. A 5-minute idle timer is only a backup. Its tmux window, shell, saved session, branch, and worktree stay. It does not count toward the Claude cap. For stall and sanity checks, a parked session that can be resumed counts as a live worker. Only an In Progress pull request with no live process and no parked session is an orphan. The swarm resumes it before it relays anything to the worker, and before or when the card moves back to In Progress, in the same window with `claude --resume <session>` or `claude --continue`. Nobody kills the window or its processes to park a worker session. See [Park a worker session](workflow.md#park-a-worker-session). This is not the Blocked column, which was formerly named Parked, and it is not the retired `parked` label.

**Pending.** The former name of the Staging column. The board option id did not change when the column was renamed. Cards kept their status. Tools must match the option id, not the name. See [Staging](#staging).

**Port parity checklist.** The `## Port parity` section of the brief for a change that ports a module, route, or service to another language or runtime. It has one item for each place where a port can act differently from the old code: working directory, settings, scopes of nested calls, runtime and libraries, operating-system cleanup, retirement and launchers, and deleted tests. The worker adds a test or writes a reason for each item, and the manager agent checks the list in Ready. See [Port parity checklist](briefs.md#port-parity-checklist).

**Pre-staging.** A separate checkout of the staging branch, on its own port on the build host. The swarm builds and smoke-tests the next staging there: main, plus every pull request in Human Review and in Ready, plus the pull request in the Staging place. Only a pre-staging that passed is deployed to the staging environment, as a fast swap. See [Pre-staging and the staging redeploy](review.md#pre-staging-and-the-staging-redeploy).

**Preview site.** A staging-like site of the real app, separate from the staging environment. It mirrors the staging branch and has its own data. Before a pull request that a person can see enters the Staging place, the swarm deploys it there, one pull request at a time, checks that the feature works, and takes the screenshots for Human Review or Ready. Then the site resets to the staging branch. See [Screenshots from a preview of the real app](review.md#screenshots-from-a-preview-of-the-real-app).

**Pull request title.** A short headline that completes the sentence "Merging this pull request will ...". It starts with a verb in the imperative.

**Ready.** The column for finished pull requests that are on the staging environment and wait on the manager agent of the board to review them there and merge them to main. A pull request without the `human-review` label comes here from Staging. A pull request with that label comes here only when the human moves its card from Human Review. That move is his approval. When a card enters Ready, by the cascade or by the human moving it from Human Review, the swarm wakes the manager agent with a plain HTTP call. At most one pull request without the `human-review` label is in Staging or in Ready at a time, so nothing pools up on staging. The coding agent was closed with `/exit`, but its tmux window, saved session, branch, and worktree stay (see Parked worker). See [Human Review and Ready](review.md#human-review-and-ready) and [Staging-first review](workflow.md#staging-first-review).

**Ready for review.** A pull request that is marked for review, not a draft. When a card moves to Auto Review, its pull request becomes ready for review.

**Root-cause rule.** Fix the cause of a finding, write a list of its neighboring cases, and test each one.

**Round.** One automated review of the current head. There is a maximum of 10 rounds. After 10 rounds without a clean Codex pass, the pull request goes to Needs Input. See [Round limit](review.md#round-limit).

**Slow track.** A maintainer mark, the `slow-track` label, that keeps a ticket in Backlog as reserve. The swarm starts slow-track tickets only while slow-track pickup is on: in the last day before the token allowance refreshes, or when the maintainer turns it on. Then they come after every other Backlog ticket. The label does not stop a pull request that is already in flight. It is the opposite of fast track. See [Milestones and labels](workflow.md#milestones-and-labels).

**Stacked pull request.** A pull request whose head also has the changes of a base pull request that is in Human Review or in Ready. Its body starts with a banner that names the base. If the manager agent or the human rejects the base, the coordinator resets the stacked pull request to its plain branch before anyone can merge it.

**Staging.** The board column, formerly named Pending, that holds zero or one pull request: the one that the swarm is now putting on staging. In it, the swarm runs the tests on the exact head, merges the pull request into pre-staging (main plus every pull request in Human Review and in Ready), smoke-tests the result, redeploys staging from the pre-staging that passed, and runs the gate. Then the card goes to Human Review when the pull request has the `human-review` label, otherwise to Ready. A pull request without that label enters only when no other pull request without it is in Staging or Ready. See [The Staging place](workflow.md#the-staging-place).

**Staging environment.** A test environment that the staging branch feeds. The staging branch is an integration branch. It is never merged into main. It must always reflect current main plus the pull requests in Human Review and in Ready, and the pull request in the Staging column. Every merge to main, including a merge by the manager agent from Ready, must get onto this server promptly. It is never taken down for a build: the swarm builds the next version in pre-staging and then redeploys fast. Thus the commit that the staging environment serves is usually a merge that contains the head of a pull request, not the head itself.

**Start hold.** A hold on work that cannot be built yet, because it needs a ticket that did not land. The card is in the Blocked column and never starts. When the hold lifts, an issue goes to Backlog and a pull request goes to In Progress. See [Start holds and merge holds](dependencies.md#start-holds-and-merge-holds).

**Stop the line.** The rule that tickets on the methodology board (Project 6) are picked before the tickets of every other board. The cross-board order is: methodology tickets, then fast-track tickets on other boards, then regular tickets on other boards. A methodology ticket is not labeled `fast-track` automatically. Within the methodology board, the usual pick order applies. See [Stop the line: the methodology board comes first](workflow.md#stop-the-line-the-methodology-board-comes-first).

**Story ticket.** A ticket with value that a user can see. It has the `story` label, and only a story ticket gets an announcement. See [Story tickets and headline-driven design](workflow.md#story-tickets-and-headline-driven-design).

**Swarm assignment.** An issue is assigned to the swarm when it is on the Project 4 card or has the swarm assignee. The `swarm` label is retired. Do not add it. An issue in Active must be assigned in this way. It must also have exactly one open linked pull request in a flow column, and it must not have the `work2` label.

**Triage.** The column where new open issues arrive, and the holding area for tickets that are not yet worked out. Nothing enters Backlog until the ticket is right. The manager agent of the board triages issues that do not have the `human-review` label: it moves each sensible issue to Backlog, merges duplicates, and closes issues that are not worth doing. An issue with the `human-review` label stays in Triage until the human reviews the design and moves it to Backlog. Bots must never move that issue out. An untagged issue also stays in Triage when it needs real input from the human (product direction, spending money, or a security trade-off), and then it carries a one-line question. It also stays when it is not yet worked out. The human decides in a comment, or by a move of the issue to Active or to Backlog. Every board has this column, including the board that tracks this methodology. Finished pull requests that wait on the human stay in Human Review. Other finished pull requests that wait on a merge stay in Ready. Draft pull requests that wait on an answer stay in Needs Input. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).

**Umbrella issue** or **tracking issue.** An issue that only tracks child tickets and asks for no change of its own. Do not file one: every issue on the board must ask for a concrete change. To group tickets, use a milestone, a label, or a plan. When an umbrella gets onto the board, the manager agent closes it. It never gets a worker or a pull request, and no pull request has a closing link to it. The `tracking` label is retired. See [Umbrella and tracking issues](workflow.md#umbrella-and-tracking-issues).

**Unblock step.** The swarm step that runs when an item lands. It finds what the item blocks, checks that every other blocker of each of those landed, and lifts the hold only then. A blocker that closed without landing does not count. It sends the item to the replanning path. See [What happens on merge](dependencies.md#what-happens-on-merge).

**Variant list.** The `## Variants` section of a parser, tree, or media issue and of its brief. The manager agent fills it in at Triage, with one row for each variant class: nested or grouped, many, empty and edge, Unicode and bad input, undo and redo, and edit sequences. The worker adds a test for each row that applies, and the manager agent checks the list in Ready. See [Variants for parser, tree, and media changes](briefs.md#variants-for-parser-tree-and-media-changes).

**work2.** A label that keeps an issue in Inbox, even when the issue has a linked pull request. The pull request of a `work2` issue still moves through the flow columns in the usual way, but it does not move the issue out of Inbox and it does not count in the Active total.

**Worker agent.** A coding agent in a terminal session. It owns one change. When its card leaves In Progress, or when it is idle, the swarm parks the worker session with `/exit`, and the terminal session stays (see Parked worker).
