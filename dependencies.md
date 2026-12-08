# Dependencies and blocking

This page tells how to record that one ticket waits on another, what the swarm does with a blocked card, and how a card becomes free again when its blockers merge. The rule is from the maintainer, 2026-12-08, 12:05-12:15 PM ET ([methodology #311](https://github.com/tangentcode/methodology/issues/311)). The unblock step is [tangentswarm #431](https://github.com/tangentcode/tangentswarm/issues/431). The rename of the Parked column to Blocked is [tangentswarm #432](https://github.com/tangentcode/tangentswarm/issues/432).

## Terms

- **Blocker.** An issue or a pull request that must land first.
- **Blocked item.** An issue or a pull request that waits on one or more open blockers.
- **Land.** A blocker lands when its pull request merges to main, or when the blocker issue closes as completed. A blocker that closes as not planned does not land. Then the blocked item needs a new plan (see [When a blocker is canceled](#when-a-blocker-is-canceled)).

## Record a dependency

Record each dependency in two places. Do both.

1. **The native relationship.** On the blocked issue, use the GitHub "blocked by" relationship (Relationships, then "Mark as blocked by"). The API is `POST /repos/{owner}/{repo}/issues/{number}/dependencies/blocked_by` with the `issue_id` of the blocker. This relationship is the source of truth. A pull request uses the relationship of the issue that it closes. When the pull request itself is the blocker or the blocked item, put the relationship on the pull request too.
2. **The `blocked` label.** Put the `blocked` label on the blocked issue and on its pull request, if it has one. The label lets a person see the hold on the board. It is not the source of truth: automation skips an item with an open native blocker, also when the label is missing.

Do not write "Depends on #N", "Needs #N", or "after #N" in a comment or in the body to record a dependency. Automation does not read those words. Prose can explain why the item waits, but the relationship records it. The older `Blocked by: owner/repo#N` lines are a fallback that automation still reads. Use them only when the native relationship cannot be set (see [Cross-repository blockers](#cross-repository-blockers)).

When a worker, the manager agent, or the coordinator finds a new dependency, that agent sets the relationship and the label at once. It writes one comment that names the blocker and says why. A dependency that is only in the session of a worker, in chat, or in a brief does not count.

## The Blocked column

The Blocked column holds the cards that wait only on tickets that did not land yet. It holds issues and pull requests. Each card in it has at least one open native blocker and the `blocked` label.

- A card that waits on a person goes to Needs Input or Triage, not to Blocked.
- A card that waits on the environment, for example on missing configuration or a service that staging does not have, goes to Needs Input. See [Blocked work](workflow.md#blocked-work).
- A card that waits only on other tickets goes to Blocked. It does not go to Backlog, and it does not go to Needs Input.

The Blocked column was formerly named Parked. The board option id did not change, so no card lost its status. Tools must match the option id, not the name. The old meaning of Parked ("we decided not to merge it yet") is retired. Parking a worker session is a different thing, and it keeps its name. See [Park a worker session](workflow.md#park-a-worker-session).

## What a blocked card does

A blocked card never starts. The fill and the pull that start workers skip each issue that has an open native blocker. They skip it also when the `blocked` label is missing, and also when its card is in Backlog or Active by mistake. No worker, no draft pull request, and no new-work slot goes to it.

The merge gates skip a blocked card. The Staging pull does not take a pull request that has an open blocker, except in the stacked case below. The manager agent does not merge a pull request to main while one of its blockers is open. The swarm does not run tests, build pre-staging, or deploy for a blocked card.

A blocked card does not count as a stall. The periodic scan does not nudge it and does not report it as waiting on the human.

## A worker that finds an unbuilt dependency

Sometimes a worker starts and then finds that its change needs code from a ticket that did not land yet. This is not a question for the human. Needs Input is only for real human decisions. The worker does this:

1. It sets the native "blocked by" relationship from its issue to the blocker, and it adds the `blocked` label to the issue and to the pull request.
2. It commits and pushes the work that it has, if that work is useful. It does not build a copy of the missing code to go around the block.
3. It writes one comment on the pull request that names the blocker and what the change needs from it.
4. It reports done through the swarm. The coordinator changes the pull request to a draft and moves the card to Blocked. The move out of In Progress parks the worker session.

If the worker cannot set the relationship, it names the blocker in its report, and the coordinator sets the relationship and the label.

If the dependency has no ticket yet, the missing work is a new issue in Triage. The worker files it only when its brief allows that. Otherwise the coordinator files it. Then the relationship points to that new issue.

## Start holds and merge holds

There are two kinds of hold. The relationship and the label are the same for both. The difference is the place of the card, and what happens when the hold lifts.

**Start hold.** The work cannot be built yet, because it needs code that did not land. The card is an issue with no pull request, or a draft pull request that stopped. The card is in the Blocked column. It never starts while the hold is on. When the hold lifts, an issue goes to Backlog and a pull request goes to In Progress. From there it goes through the normal flow.

**Merge hold.** The work is built and reviewed, but it must not merge before another change lands. An example is a change that uses an interface that an open pull request adds, or two changes that must go out in a fixed order. The pull request stays in its merge column (Auto Review, Human Review, or Ready) with the label and the relationship. It does not go to the Blocked column, because nothing must be built again. It does not enter the Staging column until each blocker is in Staging, is in Human Review, is in Ready, or has merged. Then the coordinator prepares it as a stack on that work. It does not merge to main until each blocker has merged. When the hold lifts, the swarm removes the label, and the pull request gets the usual final-check wake: it takes its turn at the Staging place, or, in Ready, the manager agent reviews it and merges it.

A worker that finds a dependency before its change is finished makes a start hold. A finished change that only must wait for its order makes a merge hold.

## What happens on merge

When an issue or a pull request lands, the unblock step runs. The merge event or the close event starts it. A periodic sweep runs the same step as a backstop, for an event that was lost.

1. **Find what the landed item unblocks.** Read the reverse relationship (`GET /repos/{owner}/{repo}/issues/{number}/dependencies/blocking`) of the merged pull request and of each issue that it closes. Also find the fallback `Blocked by:` lines that name them. Only these items are checked again.
2. **Check each one for remaining blockers.** Read its native `blocked_by` list, in every repository, and its fallback lines. If one blocker is still open, nothing changes. The item stays blocked.
3. **Lift the hold when none are left.** Remove the `blocked` label from the issue and from its pull request. Post one lift comment that names the blocker that landed last.
4. **Resume the normal flow.** A start hold moves from Blocked to Backlog (an issue with no pull request) or to In Progress (a pull request). A Backlog issue is then eligible for the pull, the same as any other Backlog issue. A pull request in In Progress resumes its parked worker session, and the coordinator rebases the branch on main first if that is necessary. A merge hold gets the final-check wake in its column.

The step is idempotent. If it runs again for the same merge, it finds no new work. A card whose blockers all landed, but that still has the label or is still in Blocked, is a stall. The periodic scan fixes it in the same run.

### When a blocker is canceled

A blocker that closes as not planned does not lift the hold. The blocked item needs a new plan, and that is a decision. The coordinator removes the dead relationship, writes a comment, and moves the issue to Triage, or the pull request to Needs Input, with the question.

## Cross-repository blockers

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

When the pull request for #806 merges, the step reads what #806 blocks: #807, #809, and #810. #809 and #810 have no open blocker left, so both lift and go to Backlog. #807 is checked too, and it stays blocked if it still has another open blocker.

At no point does a card go to Needs Input, and at no point does a person move a card by hand.
