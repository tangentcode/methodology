# Briefs

A brief is the written instruction of the manager agent to one worker agent for one change. A change is a full issue or a named part of one. The coordinator starts the worker and sends the brief. The worker must be able to start from the brief only, without a request for more context.

## One concern for each pull request

<!-- rule:briefs-one-concern -->
<div class="rule-note" id="rule-briefs-one-concern"><a class="rule-id" href="#rule-briefs-one-concern">briefs-one-concern</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/85" title="Reason">Reason #85</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

A brief asks for one concern. If an issue holds a batch of unrelated changes, split it into separate issues before the worker starts. A large pull request gets its findings over many review rounds (see [Recurring finding classes](review.md#recurring-finding-classes)).

## The contents of a brief

<!-- rule:briefs-contents -->
<div class="rule-note" id="rule-briefs-contents"><a class="rule-id" href="#rule-briefs-contents">briefs-contents</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

- **Base.** The branch name. The branch starts from the latest main, and the pull request targets main. The worker makes and pushes a first commit, and then stops. The coordinator opens the draft pull request, with a closing link to the issue, before the worker continues.
- **Where.** The files and modules that the change touches. Also any nearby code that the worker must not use again or change.
- **First step.** What to read before the worker writes code, and which decision to explain in the pull request body.
- **The issue.** The full text of the issue, copied into the brief. Then the brief is complete without other documents.
- **The choices of the human.** Each choice from the Triage comment of the human, if there is one (an issue that the manager agent approved without a comment has none; say that the manager agent approved it), and from all later answers. If the human moved the issue to Active with no comment, write the default or recommended answer for each open question. Write them in the first time. Do not let a review round find them.
- **Variants.** For a change to a parser, a tree, or media code, the variant list from the issue. See [Variants for parser, tree, and media changes](#variants-for-parser-tree-and-media-changes).
- **Port parity.** For a change that ports a module, route, or service to another language or runtime, the port parity checklist. See [Port parity checklist](#port-parity-checklist).
- **Tests.** The cases that the worker must test. If the change touches save code or handoff code, include an edit made while a save is pending, and a side effect that fails. If the change replaces or deletes user data, captures state before an `await`, or sets a mode or session state, include the tests in [Tests for code that replaces user data or awaits](review.md#tests-for-code-that-replaces-user-data-or-awaits). If the change touches a file that the team lists for these classes, write these tests in the brief, and do not delete them.
- **Acceptance.** How the human will check the result.
- **The root-cause rule.** Always include it.
- **The self-review checklist.** Always include it. It names the recurring finding classes (see [Recurring finding classes](review.md#recurring-finding-classes)).
- **Rules.** What the worker must not do. Always include this rule: workers that do verification or screenshots must use a throwaway user or a scratch root, and must never write, change, or delete files in the real staging tree of the human. Also always include this rule: after Codex passes the pull request, the worker does not add new features to it. A new feature request goes into a new pull request. See [New feature requests after a clean review](workflow.md#new-feature-requests-after-a-clean-review).
- **Reports.** What to report, and when.

## Variants for parser, tree, and media changes

<!-- rule:briefs-variants -->
<div class="rule-note" id="rule-briefs-variants"><a class="rule-id" href="#rule-briefs-variants">briefs-variants</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/140" title="Reason">Reason #140</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule records [methodology #140](https://github.com/tangentcode/methodology/issues/140). In the week of 2026-11-16 to 2026-11-23, most Codex findings on parser, tree, and media changes were structural variants that the spec did not name. The logic for the main case was correct. The spec gave only the flat case, so the first round tested only the flat case. Examples: nested spoken lines and grandchildren, groups and transforms in paths, multi-subpath paths, the order of sibling nodes, outer clips where all channels are silent, surrogate pairs and bad escapes, and nested fences and blockquotes in Markdown.

A change is a parser, tree, or media change when it reads, writes, walks, or changes one of these:

- Text in a format, such as Markdown, JSON, SVG path data, or a terminal screen.
- A tree, such as a DOM, a document outline, or nested items.
- Media, such as audio or video clips, channels, tracks, or a timeline.

For each such issue, the manager agent fills in a `## Variants` list at Triage, before it moves the issue to Backlog. The list has one row for each of these classes. A row that does not apply says "does not apply" and gives a short reason.

1. **Nested or grouped.** Children of children, groups, transforms, nested fences or quotes, sibling order.
2. **Many.** More than one channel, track, repository, subpath, or root.
3. **Empty and edge.** An empty input, a single item, all items silent or hidden, the first and the last item.
4. **Unicode and bad input.** Surrogate pairs, wide characters, bad escapes, input that is cut short, malformed input.
5. **Undo and redo.** The change can be undone and done again, and the state after undo is the state before the change.
6. **Edit sequences.** For a change to timeline, outline, or media editing. Apply each edit that the change adds, then each other edit that touches the same line, clip, or stream (cut, restore, split, join, delete a stream, undo and redo), in both orders. The state after the sequence must match the state from the same edits done in one step, including hidden or cut-out parts and linked video.

Row 6 records [methodology #430](https://github.com/tangentcode/methodology/issues/430). In the week of 2026-12-21 to 2026-12-28, late Codex rounds on timeline and outline editing found the same kind of gap: one edit was right on its own, but the state that it left was wrong after a later, different edit. Examples: a cut and then a split lost the metadata of the removed video stream, and a cut, a deleted camera stream, and then a split lost the exclusion of that stream in the split half.

The manager agent adds a row for each other variant of the feature that it knows. The brief copies the list into its `## Variants` section.

The worker adds at least one test for each row that applies before it marks the pull request ready. In the pull request body, it writes one line for each row: the test that covers it, or "does not apply" with the reason. For the edit sequences row, it adds a test for each sequence that applies, and names each sequence with its test. A row without a test or a reason is not addressed.

The manager agent checks this list before it approves the change in Ready. If a row is not addressed, it sends the change back to In Progress with the missing rows. See [Human Review and Ready](review.md#human-review-and-ready).

## Port parity checklist

<!-- rule:briefs-port-parity -->
<div class="rule-note" id="rule-briefs-port-parity"><a class="rule-id" href="#rule-briefs-port-parity">briefs-port-parity</a> <a class="rule-reason octicon-issue-opened" href="https://github.com/tangentcode/methodology/issues/421" title="Reason">Reason #421</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule records [methodology #421](https://github.com/tangentcode/methodology/issues/421). In the week of 2026-12-14 to 2026-12-21, the pull requests that ported backend routes from one language to another took the most review rounds. Many findings were the same kind of gap: the new code replied with the same bytes as the old code on the happy path, but it acted differently in the surroundings of the route. Tests that replay recorded replies of the old code do not find these gaps, and the automated reviewer did not find all of them in round 1.

A change is a port when it moves a module, route, or service from one language or runtime to another, and the old code stops serving it.

For each port, the brief has a `## Port parity` section with these items. The team page names the paths, files, and versions of each item for its own stack (see [Platform port parity](team-conventions.md#platform-port-parity)).

1. **Working directory.** Relative paths, such as file roots, static directories, and media, resolve from the same directory as in the old code, also when the old server changed its directory at start.
2. **Settings.** The port reads its settings from the same merged sources as the old code, such as each environment file of the app, and not only from the process environment.
3. **Scopes of nested calls.** Each nested call keeps the scope and the authorization of the old route, including legacy keys.
4. **Runtime and libraries.** The port works on the minimum supported runtime version. The database driver acts as the old driver did: integer size, busy timeout, quoting, and column names for empty results.
5. **Operating-system cleanup.** Cleanup that the old code got from the operating system stays. For example, child processes stop when the worker stops.
6. **Retirement and launchers.** The old loader skips each retired module, also when an old configuration still lists it. Each development launcher that starts the backend starts the new code.
7. **Deleted tests.** Port each test of the retired module, or write why each one is dropped. Never delete coverage.
8. **One test for each item.** Add at least one test for each item that applies. Start the service with the documented launch command in the test.

The worker adds the tests before it marks the pull request ready. In the pull request body, it writes one line for each item: the test that covers it, or "does not apply" with the reason. An item without a test or a reason is not addressed.

The manager agent checks this list before it approves the change in Ready. If an item is not addressed, it sends the change back to In Progress with the missing items.

## Template

```markdown
# Brief: <short title> (<issue reference>)

Work only in your own checkout. Make one pull request that targets main.
Issue: <issue reference>. Approved on <date> by the manager agent (a move to Backlog) or by the human owner (Triage comment, or a move to Active or to Backlog).
Pull request title: an imperative phrase that completes "Merging this pull request will ...". For a feature, the title says what to make, for example "Make the back button undo the last annotation while dictating".

## Base
Use branch `<branch>`. Start it from the latest main. Set the pull request base to main.
Make a first commit, push the branch, report it, and stop. Do not open
the pull request. The coordinator opens a draft pull request for this
branch, with a closing link to the issue, and tells you to continue.
Then push all your other commits to that pull request.
Never merge to main. Never deploy. Do not change the staging branch,
running services, or the checkouts of other workers.

## Where
- <module or directory>: <what is in it>
- Do not use <old code or closed approach> again.

Step 1, before you write code: read <existing mechanism>. Select the approach
that is nearest to the existing code. Explain the choice in the pull request body.

## Issue
<full issue text>

## The choices of the human
- <choice 1>
- <choice 2>

## Variants
(For a parser, tree, or media change. Copy the list from the issue. Delete this
section for other changes.)
1. Nested or grouped: <case, or "does not apply" and why>
2. Many (channels, tracks, repositories, subpaths): <case, or "does not apply" and why>
3. Empty and edge (empty, one item, all silent or hidden): <case, or "does not apply" and why>
4. Unicode and bad input (surrogate pairs, bad escapes, cut-short input): <case, or "does not apply" and why>
5. Undo and redo: <case, or "does not apply" and why>
6. Edit sequences (timeline, outline, or media editing: each new edit with each
   other edit of the same line, clip, or stream (cut, restore, split, join, delete
   a stream, undo and redo), in both orders; the state matches the same edits done
   in one step, with hidden or cut-out parts and linked video): <each sequence, or
   "does not apply" and why>
Add at least one test for each row that applies, before you mark the pull
request ready. In the pull request body, write one line for each row: the
test that covers it, or "does not apply" and the reason. For row 6, add a test
for each sequence that applies, and name each sequence with its test.

## Port parity
(For a change that ports a module, route, or service to another language or
runtime. Use the names of the team page. Delete this section for other changes.)
1. Working directory: relative paths resolve as in the old code.
2. Settings: read from the same merged sources as the old code.
3. Scopes of nested calls: the same as the old route, including legacy keys.
4. Runtime and libraries: minimum supported runtime; database driver acts as before.
5. Operating-system cleanup: child processes stop when the worker stops.
6. Retirement and launchers: the old loader skips the retired module; each
   development launcher starts the new code.
7. Deleted tests: port each test of the retired module, or write why it is dropped.
8. One test for each item that applies, with the documented launch command.
In the pull request body, write one line for each item: the test that covers
it, or "does not apply" and the reason.

## Tests
- <case>
- <case>
- If the change touches save code or handoff code: an edit made while a save
  is pending is not lost, and a side effect that fails is not reported as a
  success.
- If the change replaces or deletes user data: a test that injects each
  failure (read the old data, back it up, write the new data). After each
  failure, the old data is there.
- If the change uses a row index, the active document, or an undo stack
  after an `await`: a test that edits or switches tabs while the `await`
  is pending.
- If the change sets a mode or session state: a test for each exit path,
  including an error. After each exit, the state is clear.

## Acceptance
<how the human will check it, usually on staging>

## Root-cause rule (for each review finding)
For each finding, fix the root cause, not only the one example. In the pull
request body, write a list of the neighboring cases of the same class. Add
tests for them before you push. Never push when tests fail.
Before you push a fix, search the whole diff for the same class of bug. Fix
each instance, and add at least one test that covers the class.

## Self-review before Ready
Before you mark the pull request as ready, read your diff for each class.
In the pull request body, write one line for each class: "not in this
change", or the places that you checked and fixed.
1. Lost updates: an edit made while a save or write is pending is dropped.
2. Unserialized read-modify-write, or a reservation that is not atomic.
3. Success reported before the action succeeds, or the attempt recorded
   in place of the result.
4. State that goes stale: check mergeability, CI, review state, and open
   questions again just before the action.
5. Lost repository or board scope: pass the repository through, and
   include it in each key for deduplication.
6. Any code that replaces or deletes user data: make it fail at each step
   (read old, back up, write new) and prove nothing is lost. Add a test
   that injects each failure.
7. After every `await`, re-resolve row indices, the active document, and
   the undo stack you captured before it. Add a test that edits or
   switches tabs while the `await` is pending.
8. Mode or session state you set (scripted dictation, transcript maps)
   must be cleared on every exit path, including errors.
9. <class for this project, if any>

## Rules
- Start the branch from main. The base is main. Push a first commit and wait for the draft pull request from the coordinator.
- Do not merge or deploy. Do not change the staging branch or running services.
- Do not resolve review threads.
- After Codex passes this pull request, do not add new features to it. Push only fixes for review findings and rebases. Send a new feature request to the coordinator. It goes into a follow-up issue and a new pull request (see workflow.md, New feature requests after a clean review).
- Keep temporary files in your own working directory, not in a shared temporary directory.
- Workers that do verification or screenshots must use a throwaway user or a scratch root. They must never write, change, or delete files in the real staging tree of the human.
- If a person can see the change: local screenshots, such as from a Vite harness, help you while you work. They are not review evidence. The review screenshots come from the preview check of the real app before the Staging place (see review.md, Screenshots from a preview of the real app).
- To attach an image to an issue, a pull request body, or a comment with no browser, use the GitHub attachment upload or the swarm-shots branch (see tooling.md, Attach an image with no browser). Never use a relative file name or an outside image host.
- If the change needs a ticket that did not land, or fails because of a problem outside its scope that is a separate ticket: do not ask how to continue, and do not call needs_input. Set the native "blocked by" relationship and the `blocked` label, push the useful work, write one comment that names the blocker, and report done. The card goes to Blocked (see dependencies.md, A worker that finds an unbuilt dependency).
- <rule for secrets, if the change touches credentials>
- Write issues, pull request bodies, commit messages, and replies in ASD-STE100 style, in ASCII only (see working-agreements.md, Writing style).
- Run only the targeted tests for the files that you changed. Report the number of tests that pass.

## Reports
When you are finished, or when you wait on review, report the head commit and the number of tests that pass.
```

## How to send findings

<!-- rule:briefs-send-findings -->
<div class="rule-note" id="rule-briefs-send-findings"><a class="rule-id" href="#rule-briefs-send-findings">briefs-send-findings</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

When the coordinator sends a review finding to a worker, the message includes:

- The finding, as a quote, with its file and line.
- The root-cause rule.
- Each choice of the human that has an effect on the fix.

Send one complete message for each round. Do not send many partial messages. Before you send, look at the input box of the worker. Text that is already there is usually a suggestion from the agent, not an instruction from the human. Do not submit it.
