# Dependencies and blocking

This page tells how to record that one ticket waits on another, what the swarm does with a blocked card, and how a card becomes free again when its blockers merge. The rule is from the maintainer, 2026-12-08, 12:05-12:15 PM ET ([methodology #311](https://github.com/tangentcode/methodology/issues/311)). The unblock step is [tangentswarm #431](https://github.com/tangentcode/tangentswarm/issues/431). The rename of the Parked column to Blocked is [tangentswarm #432](https://github.com/tangentcode/tangentswarm/issues/432).

## Terms

- **Blocker.** An issue or a pull request that must land first.
- **Blocked item.** An issue or a pull request that has one or more unlanded blockers.
- **Land.** A blocker lands when its pull request merges to main, or when the blocker issue closes as completed. Only a landed blocker frees the item.
- **Unlanded blocker.** A blocker that did not land yet. It is open, or it is dead.
- **Dead blocker.** A blocker that closed without landing: an issue closed as not planned, or a pull request closed without a merge. A dead blocker never frees the item. The item needs a new plan (see [When a blocker is canceled](#when-a-blocker-is-canceled)).

Every rule on this page tests whether each blocker landed, not whether it is open. A closed blocker is not the same as a landed blocker.

## Record a dependency

<!-- rule:dependencies-record-a-dependency -->
<div class="rule-note" id="rule-dependencies-record-a-dependency"><a class="rule-id" href="#rule-dependencies-record-a-dependency">dependencies-record-a-dependency</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/311" title="Reason">Reason #311</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/cb72a0ac0167debddb71d41385a0f793b7ae41d0/tangentswarm/blockers.py#L1" title="Implementation">blockers.py:1</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/cb72a0ac0167debddb71d41385a0f793b7ae41d0/tangentswarm/blocked.py#L1" title="Implementation">blocked.py:1</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Record each dependency in two places. Do both.

1. **The native relationship.** On the blocked issue, use the GitHub "blocked by" relationship (Relationships, then "Mark as blocked by"). The API is `POST /repos/{owner}/{repo}/issues/{number}/dependencies/blocked_by` with the `issue_id` of the blocker. This relationship is the source of truth. A pull request uses the relationship of the issue that it closes. When the pull request itself is the blocker or the blocked item, put the relationship on the pull request too.
2. **The `blocked` label.** Put the `blocked` label on the blocked issue and on its pull request, if it has one. The label lets a person see the hold on the board. It is not the source of truth: automation skips an item with an unlanded native blocker, also when the label is missing.

Do not write "Depends on #N", "Needs #N", or "after #N" in a comment or in the body to record a dependency. Automation does not read those words. Prose can explain why the item waits, but the relationship records it. The older `Blocked by: owner/repo#N` lines are a fallback that automation still reads. Use them only when the native relationship cannot be set (see [Cross-repository blockers](#cross-repository-blockers)).

When a worker, the manager agent, or the coordinator finds a new dependency, that agent sets the relationship and the label at once. It writes one comment that names the blocker and says why. A dependency that is only in the session of a worker, in chat, or in a brief does not count.

## The Blocked column

<!-- rule:dependencies-blocked-column -->
<div class="rule-note" id="rule-dependencies-blocked-column"><a class="rule-id" href="#rule-dependencies-blocked-column">dependencies-blocked-column</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/432" title="Reason">Reason tangentswarm#432</a> <a class="rule-impl octicon-git-merge" href="https://github.com/tangentcode/tangentswarm/pull/437" title="Implementation">tangentswarm#437</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The Blocked column holds the cards that wait only on tickets that did not land yet. It holds issues and pull requests. Each card in it has at least one open native blocker and the `blocked` label. A card with a dead blocker does not stay in Blocked: it goes to the replanning path.

- A card that waits on a person goes to Needs Input or Triage, not to Blocked.
- A card that waits on the environment, for example on missing configuration or a service that staging does not have, goes to Needs Input. See [Blocked work](workflow.md#blocked-work).
- A card that waits only on other tickets goes to Blocked. It does not go to Backlog, and it does not go to Needs Input.

The Blocked column was formerly named Parked. The board option id did not change, so no card lost its status. Tools must match the option id, not the name. The old meaning of Parked ("we decided not to merge it yet") is retired. Parking a worker session is a different thing, and it keeps its name. See [Park a worker session](workflow.md#park-a-worker-session).

## What a blocked card does

<!-- rule:dependencies-blocked-card -->
<div class="rule-note" id="rule-dependencies-blocked-card"><a class="rule-id" href="#rule-dependencies-blocked-card">dependencies-blocked-card</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/311" title="Reason">Reason #311</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/cb72a0ac0167debddb71d41385a0f793b7ae41d0/tangentswarm/blockers.py#L1" title="Implementation">blockers.py:1</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/cb72a0ac0167debddb71d41385a0f793b7ae41d0/tangentswarm/blocked.py#L1" title="Implementation">blocked.py:1</a></div>
<!-- /rule -->

A blocked card never starts. The fill and the pull that start workers skip each issue that has an unlanded native blocker, open or dead. They skip it also when the `blocked` label is missing, and also when its card is in Backlog or Active by mistake. No worker, no draft pull request, and no new-work slot goes to it.

The merge gates skip a blocked card. The Staging pull does not take a pull request that has an unlanded blocker, except in the stacked case below. The manager agent does not merge a pull request to main until each of its blockers landed. The swarm does not run tests, build pre-staging, or deploy for a blocked card.

A blocked card does not count as a stall. The periodic scan does not nudge it and does not report it as waiting on the human.

## A worker that finds an unbuilt dependency

<!-- rule:dependencies-unbuilt-dependency -->
<div class="rule-note" id="rule-dependencies-unbuilt-dependency"><a class="rule-id" href="#rule-dependencies-unbuilt-dependency">dependencies-unbuilt-dependency</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/311" title="Reason">Reason #311</a> <a class="rule-impl octicon-git-merge" href="https://github.com/tangentcode/tangentswarm/pull/437" title="Implementation">tangentswarm#437</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Sometimes a worker starts and then finds that its change needs code from a ticket that did not land yet. This is not a question for the human. Needs Input is only for real human decisions. The worker does not call `needs_input`, does not ask how to continue, and does not ask in its pane ([methodology #399](https://github.com/tangentcode/methodology/issues/399)). The card goes straight to Blocked, with no stop in Needs Input. The worker does this:

1. It sets the native "blocked by" relationship from its issue to the blocker, and it adds the `blocked` label to the issue and to the pull request.
2. It commits and pushes the work that it has, if that work is useful. It does not build a copy of the missing code to go around the block.
3. It writes one comment on the pull request that names the blocker and what the change needs from it.
4. It reports done through the swarm. The coordinator changes the pull request to a draft and moves the card to Blocked. The move out of In Progress parks the worker session.

If the worker cannot set the relationship, it names the blocker in its report, and the coordinator sets the relationship and the label.

If the dependency has no ticket yet, the missing work is a new issue in Triage. The worker files it only when its brief allows that. Otherwise the coordinator files it. Then the relationship points to that new issue.

The same applies when the change cannot pass because of a problem that it did not cause and that is outside its scope. An example is a test failure that comes from a defect in the existing test harness. The fix of that problem is a separate ticket, and that ticket is the blocker. The worker names the problem and the failing tests in its report. It does not fix the problem in its own pull request, and it does not ask the human what to do.

Examples from the platform board ([methodology #399](https://github.com/tangentcode/methodology/issues/399)):

- [platform #1054](https://github.com/tangentcode/platform/issues/1054) (pull request [#1072](https://github.com/tangentcode/platform/pull/1072)) waits on [platform #1053](https://github.com/tangentcode/platform/issues/1053) (pull request [#1058](https://github.com/tangentcode/platform/pull/1058)). Its card goes to Blocked, not to Needs Input.
- [platform #1064](https://github.com/tangentcode/platform/issues/1064) (pull request [#1081](https://github.com/tangentcode/platform/pull/1081)) had test failures that came from an existing test-harness problem. That problem is now [platform #1142](https://github.com/tangentcode/platform/issues/1142), and #1142 is the blocker. The card goes to Blocked, not to Needs Input.

A worker calls `needs_input` only when a person must decide something: product direction, spending money, a security trade-off, or a missing item from the environment, such as configuration or a credential. A ticket that did not land is never such a question.

## Start holds and merge holds

<!-- rule:dependencies-start-and-merge-holds -->
<div class="rule-note" id="rule-dependencies-start-and-merge-holds"><a class="rule-id" href="#rule-dependencies-start-and-merge-holds">dependencies-start-and-merge-holds</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/311" title="Reason">Reason #311</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/cb72a0ac0167debddb71d41385a0f793b7ae41d0/tangentswarm/blockers.py#L1" title="Implementation">blockers.py:1</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/cb72a0ac0167debddb71d41385a0f793b7ae41d0/tangentswarm/blocked.py#L1" title="Implementation">blocked.py:1</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

There are two kinds of hold. The relationship and the label are the same for both. The difference is the place of the card, and what happens when the hold lifts.

**Start hold.** The work cannot be built yet, because it needs code that did not land. The card is an issue with no pull request, or a draft pull request that stopped. The card is in the Blocked column. It never starts while the hold is on. When the hold lifts, an issue goes to Backlog and a pull request goes to In Progress. From there it goes through the normal flow.

**Merge hold.** The work is built and reviewed, but it must not merge before another change lands. An example is a change that uses an interface that an open pull request adds, or two changes that must go out in a fixed order. The pull request stays in its merge column (Auto Review, Human Review, or Ready) with the label and the relationship. It does not go to the Blocked column, because nothing must be built again. It does not enter the Staging column until each blocker is in Staging, is in Human Review, is in Ready, or has merged. Then the coordinator prepares it as a stack on that work. It does not merge to main until each blocker has merged. When the hold lifts, the swarm removes the label, and the pull request gets the usual final-check wake: it takes its turn at the Staging place, or, in Ready, the manager agent reviews it and merges it.

A worker that finds a dependency before its change is finished makes a start hold. A finished change that only must wait for its order makes a merge hold.

## What happens on merge

<!-- rule:dependencies-on-merge -->
<div class="rule-note" id="rule-dependencies-on-merge"><a class="rule-id" href="#rule-dependencies-on-merge">dependencies-on-merge</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/311" title="Reason">Reason #311</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/cb72a0ac0167debddb71d41385a0f793b7ae41d0/tangentswarm/blocked.py#L1" title="Implementation">blocked.py:1</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

When an issue or a pull request lands, the unblock step runs. The merge event or the close event starts it. A periodic sweep runs the same step as a backstop, for an event that was lost.

1. **Find what the landed item unblocks.** Read the reverse relationship (`GET /repos/{owner}/{repo}/issues/{number}/dependencies/blocking`) of the merged pull request and of each issue that it closes. Also find the fallback `Blocked by:` lines that name them. Only these items are checked again.
2. **Check that each blocker landed.** Read its native `blocked_by` list, in every repository, and its fallback lines. For each blocker, check that it landed: a merged pull request, or an issue closed as completed. Do not count a closed blocker as landed. If one blocker is still open, nothing changes, and the item stays blocked. If one blocker is dead, do not lift the hold. Send the item to the replanning path in [When a blocker is canceled](#when-a-blocker-is-canceled).
3. **Lift the hold only when every blocker landed.** Remove the `blocked` label from the issue and from its pull request. Post one lift comment that names the blocker that landed last.
4. **Resume the normal flow.** A start hold moves from Blocked to Backlog (an issue with no pull request) or to In Progress (a pull request). A Backlog issue is then eligible for the pull, the same as any other Backlog issue. A pull request in In Progress resumes its parked worker session, and the coordinator rebases the branch on main first if that is necessary. A merge hold gets the final-check wake in its column.

The step is idempotent. If it runs again for the same merge, it finds no new work. The result does not depend on the order of the events: a merge that is seen before the close of a dead blocker still finds the dead blocker in step 2. A card whose blockers all landed, but that still has the label or is still in Blocked, is a stall. The periodic scan fixes it in the same run. A card with a dead blocker is never lifted by the scan. If it is still held, the scan sends it to the replanning path.

### When a blocker is canceled

A dead blocker does not lift the hold. A blocker that closes as not planned, or a pull request that closes without a merge, is dead. The blocked item needs a new plan, and that is a decision for the human or the manager agent. The close event of the blocker, the unblock step, or the periodic scan starts the replanning path, whichever sees the dead blocker first. The path does this:

1. It removes the `blocked` label from the item and from its pull request, so that the item is no longer held for automatic resumption.
2. It keeps the dead relationship. Thus the fill and the pull still skip the item, and the unblock step and the scan cannot lift it.
3. It writes one comment that names the dead blocker and asks for a new plan.
4. It moves an issue to Triage, and a pull request to Needs Input as a draft.

The unblock step and the scan act only on items that are held: items with the `blocked` label or in the Blocked column. An item on the replanning path has neither, so they do not touch it. The decision comes from a person: remove the dead relationship, link a new blocker (then the item is blocked again), or close the item. Only after that does the item go back into the normal flow.

## Cross-repository blockers

<!-- rule:dependencies-cross-repo -->
<div class="rule-note" id="rule-dependencies-cross-repo"><a class="rule-id" href="#rule-dependencies-cross-repo">dependencies-cross-repo</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/311" title="Reason">Reason #311</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/cb72a0ac0167debddb71d41385a0f793b7ae41d0/tangentswarm/blockers.py#L1" title="Implementation">blockers.py:1</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

A blocker can be in a different repository from the blocked item. For example, a product change waits on a swarm change, or a methodology rule waits on the tool that runs it.

- Use the native relationship across repositories, the same as inside one repository. The relationship can name an issue in another repository.
- When the native relationship cannot be set, for example because GitHub refuses it for that pair of repositories, write one line per blocker in the body of the blocked issue, in the form `Blocked by: owner/repo#N`. Automation reads these lines as a fallback. Also add the `blocked` label.
- The unblock step checks blockers in every repository. A merge in one repository starts the step for the items that it blocks in other repositories. The periodic sweep covers the repositories that send no event to the swarm.
- The same start-hold and merge-hold rules apply. A cross-repository blocker lands when its own pull request merges to its own main, not when it is deployed. If the blocked item needs the blocker to be deployed too, say so in the comment. The deploy is then a decision for the human.

## Example: the gs-phaser chain

The gs-phaser tickets on the platform board are a chain of start holds. On 2026-12-08, their native relationships were:

| Issue | Blocked by | Blocks |
|---|---|---|
| [platform #806](https://github.com/tangentcode/platform/issues/806) Scene editor keyframe sliders | #803 (closed), #804, #805 (closed), #411 | #807, #809, #810 |
| [platform #809](https://github.com/tangentcode/platform/issues/809) Stepped diagram editor tab | #803 (closed), #804, #805 (closed), #806 | #807 |
| [platform #810](https://github.com/tangentcode/platform/issues/810) Nested phasers driven by `nt` | #803 (closed), #804, #806 | |

Each of the three has the `blocked` label, and each card is in Blocked. None of them starts, though #803 and #805 have landed.

When #804 merges, the unblock step reads what #804 blocks and checks #806, #809, and #810 again. Each still has an open blocker: #806 waits on #411, and #809 and #810 wait on #806. All three stay blocked. The step changes nothing.

When #411 merges after that, the step checks #806 again. Now no blocker is open. The step removes the label, posts the lift comment, and moves #806 from Blocked to Backlog. The next pull starts a worker for it in the usual way.

When the pull request for #806 merges, the step reads what #806 blocks: #807, #809, and #810. Every blocker of #809 and #810 has now landed, so both lift and go to Backlog. #807 is checked too, and it stays blocked if another of its blockers did not land.

At no point does a card go to Needs Input, and at no point does a person move a card by hand.
