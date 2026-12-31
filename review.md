# Review

## Layers

<!-- rule:review-layers -->
<div class="rule-note" id="rule-review-layers"><a class="rule-id" href="#rule-review-layers">review-layers</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

A change goes through four reviews, in this sequence:

1. **Coordinator pre-check**, before the first automated review.
2. **Automated review**, for a maximum of 10 rounds. After 10 rounds without a clean pass, the pull request goes to Needs Input.
3. **Coordinator post-check**, after the automated review is clean and before the pull request goes to staging.
4. **Final check**, after the change runs on staging. Every pull request goes to Ready, where the manager agent of the board reviews it on staging and merges it. A pull request with the `human-review` label first goes to Human Review, where the human tests it on staging and approves it by moving its card to Ready.

The checks of the coordinator find problems that the automated reviewer does not look for. Examples: a change that does more or less than the issue asked, a missing test, an instruction in the brief that the worker did not obey, or a change to files outside its scope.

## Coordinator checks

<!-- rule:review-coordinator-checks -->
<div class="rule-note" id="rule-review-coordinator-checks"><a class="rule-id" href="#rule-review-coordinator-checks">review-coordinator-checks</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The pre-check asks these questions:

- Does the change agree with the issue and the brief, and do nothing more?
- Does the branch start from main, and is the base main?
- Do tests cover the change? Do the targeted local tests pass? Also look at the CI results for the current head, if they are available. Drafts do not run full suites.
- Did the worker report the number of tests that pass?

The post-check does the pre-check again on the current head. It also asks:

- Is each P1 and P2 finding fixed, and is its thread resolved?
- Does the pull request body give the neighboring cases for each fix?
- Does the pull request body have a self-review line for each recurring finding class?
- For a parser, tree, or media change, does the pull request body have a line for each row of the `## Variants` list, with a test or a reason? See [Variants for parser, tree, and media changes](briefs.md#variants-for-parser-tree-and-media-changes).
- Can the pull request merge into main?

When a change touches timing, concurrency, or shared state, the coordinator makes sure that the related tests passed two times. Local test runs stay targeted and throttled. Full suites run in GitHub Actions.

## Tests and CI

<!-- rule:review-tests-and-ci -->
<div class="rule-note" id="rule-review-tests-and-ci"><a class="rule-id" href="#rule-review-tests-and-ci">review-tests-and-ci</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/320" title="Reason">Reason #320</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/startupfail.py#L111" title="Implementation">startupfail.py:111</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The maintainer set this policy on 2026-11-07. Before that, on the same day, pull request CI was off to decrease the Actions costs, and full suites ran on the shared build machine. Those suites used all the memory, and the machine had to restart.

- Full suites run in GitHub Actions on Linux. They run for each push to main. For a pull request, they run one time on its head, when the coordinator starts them in the [Staging place](workflow.md#the-staging-place). A push to a pull request branch does not start them, so review rounds cost no test runs. A newer manual run on the same branch cancels the older run. (This replaces the rule of 2026-11-07 that ran them for each push to a pull request that is ready for review, and the CI column of 2026-12-04.)
- Windows tests run one time each week only. They do not run for pull request pushes or for manual starts.
- Workers run locally only the targeted test files that they changed. Use one test worker process. For example, with Vitest: `--maxWorkers=1 --no-file-parallelism`. Broad validation runs in Actions.
- All local test runs and headless browser runs use the shared slot throttle. The throttle lets two runs operate at the same time across all workers. Each run also stays inside the worker resource limit in [working-agreements.md](working-agreements.md).
- Before each staging deploy, the swarm runs a quick smoke test of the merged result in pre-staging. See [Pre-staging and the staging redeploy](#pre-staging-and-the-staging-redeploy). After a merge into the staging branch, the shared build machine runs only quick staging smoke checks. It makes sure of the deployed commit and the site authentication, and it runs a remote smoke test. It never runs full suites.
- A pull request leaves the Staging place only when each Linux test workflow that applies has a green manual run on the current head. The coordinator looks up those workflow runs by the head SHA, not the pull request check list, because a manual run is attached to the branch and the commit, not automatically as a pull request check. A later skipped pull-request run on the same head must not hide an earlier green manual run. A skipped run is not green, except for a workflow that the path filters of the change skip, which does not apply. The results of an older head do not count. The tests do not check the merge of the pull request with other work. The smoke test of the merged result does.

## Test tiers

<!-- rule:review-test-tiers -->
<div class="rule-note" id="rule-review-test-tiers"><a class="rule-id" href="#rule-review-test-tiers">review-test-tiers</a> <a class="rule-reason octicon-issue-opened" href="https://github.com/tangentcode/tangentswarm/issues/1026" title="Reason">Reason tangentswarm#1026</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule is from 2026-12-30, 10:00 AM ET. The maintainer decided that tangentswarm follows the same basic test rules as platform, and that these rules are written here. Platform has followed them since 2026-12-28 ([platform #1363](https://github.com/tangentcode/platform/issues/1363), [tangentswarm #918](https://github.com/tangentcode/tangentswarm/issues/918), [PR #950](https://github.com/tangentcode/tangentswarm/pull/950)). Where the older text in [Tests and CI](#tests-and-ci) says that full suites run in GitHub Actions, this section is the current rule for the repositories below: their full suites run hourly on main, on tcode.

### The basic rule

Every board's repositories follow the same basic rule. There are two tiers:

- **Fast unit tier, at merge and deploy.** The checks before a merge, and the deploy, run only the repository's fast unit tests. They do not run the full suite, heavy integration tests, or drives of the real app. The unit tier is a fixed, named set of tests. It is not a guess about which tests a change can touch.
- **Full suite, hourly on main.** Once an hour, on tcode, the full suite of main runs, and only when main has new merges since the last finished run. Every run that executes reports its result where people can see it.

Workers still run only the test files they add or change, through the shared test slot.

### A red hourly run

- Each run that executes posts a commit status on the tested main commit and a report comment on the repository's results issue. It also tells the board bot.
- When the run is red, the board bot, or the swarm for tangentswarm, opens a `bug` ticket in that repository, links the report, and puts the ticket on the board. For platform, minbot does this, and the reports go to [platform #1366](https://github.com/tangentcode/platform/issues/1366). Examples are [platform #1457](https://github.com/tangentcode/platform/issues/1457), [platform #1459](https://github.com/tangentcode/platform/issues/1459) and [platform #1540](https://github.com/tangentcode/platform/issues/1540).
- A run that was killed, timed out, or failed in setup has no result. It is not a pass, and the next hourly check tries again.
- A check that skips because main has no new merges posts nothing.

### One test suite at a time on tcode

On 2026-12-30 the maintainer agreed that only one test suite runs at a time on tcode while he renders videos. Every suite on tcode takes the shared lock `~/.cache/test-slot/serial.lock` before it runs, and waits for it when another suite holds it. The file `~/.config/test-slot-serial.off` turns this off. Time spent waiting for the lock does not count against a suite's time limit. This covers the platform merge checks, the hourly full runs of platform and tangentswarm, and the tangentswarm merge gate and deploy.

### Each repository

| Repository | Fast unit tier at merge and deploy | Full suite hourly on main |
|---|---|---|
| tangentcode/platform | The bounded `unit-core` and `unit-*` suites of `scripts/test-suites` for the changed areas, plus the changed test files. Never the whole Vitest suite, and never the `mna-app` or `mna-diagram` drives. | `~/bin/platform-full-ci`, started by `platform-full-ci.timer`. Reports on [platform #1366](https://github.com/tangentcode/platform/issues/1366). |
| tangentcode/tangentswarm | Every test file that is not in the checked-in list `tests/full-only.txt`. The set does not depend on the change, and a new test file is in it. The deploy does not run the tests again for a tree that passed before the merge. | `python -m tangentswarm.hourlyci run`, started by `swarm-hourly-tests.timer` at half past each hour. Reports on [tangentswarm #1041](https://github.com/tangentcode/tangentswarm/issues/1041). The swarm opens the `bug` ticket of a red run itself, and only while no earlier one is open. |

## Round limit

<!-- rule:review-round-limit -->
<div class="rule-note" id="rule-review-round-limit"><a class="rule-id" href="#rule-review-round-limit">review-round-limit</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/183" title="Reason">Reason tangentswarm#183</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/codexrounds.py#L155" title="Implementation">codexrounds.py:155</a></div>
<!-- /rule -->

Automated review has a maximum of 10 rounds. After 10 rounds without a clean Codex pass, the coordinator does not request another review. It moves the pull request to Needs Input, with a question on the pull request that says it has had 10 Codex rounds without passing and lists the open findings. The worker stops, as it does for any other Needs Input question. The code for this is [tangentswarm #183](https://github.com/tangentcode/tangentswarm/issues/183).

A finding that arrives late, after a card is in Human Review, also counts. The card goes back to In Progress until the fix is done.

Each review request has a time limit of 30 minutes. The coordinator records when it asked, and for which head. An acknowledgement, such as a reaction, is not a review. If no review of that head arrives in time, the coordinator asks one more time. If the second request also passes its time limit, the coordinator marks the pull request as timed out. It counts the round as used, tells the human in its next report, and starts its post-check.

## The root-cause rule

<!-- rule:review-root-cause -->
<div class="rule-note" id="rule-review-root-cause"><a class="rule-id" href="#rule-review-root-cause">review-root-cause</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Use the same procedure for each finding, from all reviewers:

1. Find the root cause, not only the line that the reviewer shows.
2. Write a list of the neighboring cases of the same class. For example, if one input path does not validate, examine each input path.
3. Fix the root cause, so that the fix covers all the cases.
4. Add a test for each case.
5. Give the cases in the pull request body and in the report to the coordinator.

The coordinator puts this rule in each message that sends a finding. If a second round finds one more case of the same class, the first fix did not find the root cause. Then the worker must tell what the real cause was.

Before you push a fix for a finding, search the whole diff for the same class of bug. Fix each instance. Add at least one test that covers the class, not only the line that the reviewer shows.

## Recurring finding classes

<!-- rule:review-recurring-classes -->
<div class="rule-note" id="rule-review-recurring-classes"><a class="rule-id" href="#rule-review-recurring-classes">review-recurring-classes</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/85" title="Reason">Reason #85</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule, from 2026-11-17, records [methodology #85](https://github.com/tangentcode/methodology/issues/85). In the week of 2026-11-09 to 2026-11-16, Codex gave 201 inline findings. Most of them were in a small number of classes. Each review reports only a few findings, so a large pull request lets the same class come back round after round. One pull request had 33 findings in 15 reviews.

These classes come back most:

1. **Lost updates during async work.** An edit made while a save, a Save As, or a write is pending gets dropped or overwritten.
2. **Unserialized read-modify-write.** Two writers read the same value, change it, and write it back, and one change is lost. A reservation, such as a slot, a once-key, or a file name, is not atomic.
3. **Success reported before it happens.** Code marks a handoff, a relay, or a route as done before the action succeeds. Or it records the attempt, not the result.
4. **State that goes stale before an action.** Code reads mergeability, CI, the Codex state, or open questions, and later acts on the old value. Check each value again just before the action.
5. **Lost repository or board scope.** In code for many repositories, a function does not get the repository, or a key for deduplication does not include the repository.
6. **A failure path that loses user data.** Code replaces or deletes user data, and one step fails: the read of the old data, the backup, or the write of the new data. The code continues, and the old data is lost. Make each step fail, one at a time, and prove that nothing is lost.
7. **State captured before an `await` and used after it.** Code captures a row index, the active document, or an undo stack before an `await`, and uses it after the `await`. While the `await` is pending, the user edits, switches tabs, or closes the document. After each `await`, find the row, the document, and the undo stack again.
8. **Mode or session state that stays after the operation ends.** Code sets a mode or session state, such as scripted dictation or a transcript map. One exit path, often an error, does not clear it. Clear it on each exit path, including errors.

Classes 6, 7, and 8 record [methodology #241](https://github.com/tangentcode/methodology/issues/241). In the week of 2026-11-30 to 2026-12-07, Codex found them again and again on editor and media pull requests. For example, one pull request replaced a clip when it could not back up the old clip. Another used a row index that it got before an `await`.

A project adds its own classes. Examples: terminal-screen parsing that breaks on wide characters, line wraps, or prompt glyphs; timeline seek and hold state in an animation plugin.

### Self-review before Ready

<!-- rule:review-self-review -->
<div class="rule-note" id="rule-review-self-review"><a class="rule-id" href="#rule-review-self-review">review-self-review</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/85" title="Reason">Reason #85</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Before the worker marks a pull request as ready, it reads its own diff for each class on the list. For each class, it writes one line in the pull request body: "not in this change", or the places that it checked and fixed.

For a parser, tree, or media change, the worker also adds at least one test for each row of the `## Variants` list that applies. It writes one line for each row in the pull request body: the test that covers it, or "does not apply" and the reason. See [Variants for parser, tree, and media changes](briefs.md#variants-for-parser-tree-and-media-changes).

### Tests for save and handoff code

<!-- rule:review-save-handoff-tests -->
<div class="rule-note" id="rule-review-save-handoff-tests"><a class="rule-id" href="#rule-review-save-handoff-tests">review-save-handoff-tests</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/85" title="Reason">Reason #85</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

When a change touches save code or handoff code, it includes these tests:

- An edit made while a save is pending. The edit must not be lost.
- A side effect that fails. The code must not report success, and the recorded state must show the failure.

### Tests for code that replaces user data or awaits

<!-- rule:review-replace-await-tests -->
<div class="rule-note" id="rule-review-replace-await-tests"><a class="rule-id" href="#rule-review-replace-await-tests">review-replace-await-tests</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/241" title="Reason">Reason #241</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

These tests cover classes 6, 7, and 8:

- When a change replaces or deletes user data, add a test that injects each failure: the read of the old data, the backup, and the write of the new data. After each failure, the old data must be there and must be correct.
- When a change uses a row index, the active document, or an undo stack after an `await`, add a test that edits the rows or switches tabs while the `await` is pending. The result must go to the correct row, document, and undo stack.
- When a change sets a mode or session state, add a test for each exit path, including an error. After each exit, the state must be clear.

A team can name the files and modules where these classes occur most. A brief for a change to those files repeats the three self-review lines and these tests. See [team-conventions.md](team-conventions.md).

### Review guidelines in AGENTS.md

<!-- rule:review-agents-md-guidelines -->
<div class="rule-note" id="rule-review-agents-md-guidelines"><a class="rule-id" href="#rule-review-agents-md-guidelines">review-agents-md-guidelines</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/85" title="Reason">Reason #85</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Codex reads the "Review guidelines" section of the AGENTS.md file of a project. Put the same list of classes there, with this instruction: when you find one instance of a class, report every instance of that class in the diff in the same review. Then one round finds the whole class.

## Threads

<!-- rule:review-threads -->
<div class="rule-note" id="rule-review-threads"><a class="rule-id" href="#rule-review-threads">review-threads</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Workers do not resolve review threads. The coordinator resolves a thread after it checks the fix on the current head. Thus only one party says that a finding is closed.

## Act on a clean review

<!-- rule:review-act-on-clean -->
<div class="rule-note" id="rule-review-act-on-clean"><a class="rule-id" href="#rule-review-act-on-clean">review-act-on-clean</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/10" title="Reason">Reason #10</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/advance.py#L6" title="Implementation">advance.py:6</a></div>
<!-- /rule -->

A clean review is also an event. The latest automated review of the current head can be clean, with no open P1 or P2 threads. Then the automation of the coordinator immediately starts the post-check. If the post-check passes, the pull request waits in Auto Review for the Staging place, with a MinBot pass comment on the head. A change that a person can see first goes through the preview check, and only a pass keeps it in the queue. See [Screenshots from a preview of the real app](#screenshots-from-a-preview-of-the-real-app). The coordinator does not start a staging merge or a gate at this point. See [The Staging step](#the-staging-step). It does not wait for the worker, because the worker is usually already finished. The periodic scan counts a clean review with no post-check after it as a stall.

After a clean review, the pull request takes no new features. Later pushes are only fixes for review findings and rebases. A new feature request goes into a follow-up issue and a new pull request. See [New feature requests after a clean review](workflow.md#new-feature-requests-after-a-clean-review).

## Screenshots from a preview of the real app

<!-- rule:review-preview-screenshots -->
<div class="rule-note" id="rule-review-preview-screenshots"><a class="rule-id" href="#rule-review-preview-screenshots">review-preview-screenshots</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/67" title="Reason">Reason #67</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/gatechecks.py#L273" title="Implementation">gatechecks.py:273</a></div>
<!-- /rule -->

This rule, from 2026-11-14, records the maintainer decision on [methodology #67](https://github.com/tangentcode/methodology/issues/67). Platform PR #476 reached Human Review with screenshots from a local Vite page that showed the component outside the app. The feature did not work in the real app.

The screenshots of a change that a person can see come from a staging-like preview of the real app. The swarm takes them, and checks that the feature works there, before the pull request enters the Staging place. Then the move from Staging to Human Review or to Ready stays only a card move, with no wait.

- **The preview site.** Each app has a separate preview site. It runs the same build of the real app as the staging site of that app, and it mirrors the staging branch (`work`). It has its own data. It must not write to the staging database.
- **One pull request at a time.** The preview check runs in the background, upstream of the Staging place, for one pull request at a time. It does not take the shared lock of the staging merge, so it never slows a Staging step.
- **The steps.** When a pull request that a person can see passes the automated review and the post-check, the swarm merges its head onto a copy of the staging branch. It deploys that copy to the preview site and confirms that the site serves it. It takes the screenshots there, and it checks that the feature works there. Then it resets the preview site back to the staging branch. The preview check never changes the staging branch, main, or the branch of the pull request.
- **The result.** If the check passes, the pull request keeps its place in the queue for the Staging place, and the preview screenshots go into the pull request description for Human Review or Ready. If the check fails, the card goes back to In Progress with the failed step and the last screenshot. Only pull requests that pass can enter Staging.
- **What does not count.** A screenshot of an isolated component page, such as a local Vite harness or a story page, is never review evidence. Local screenshots are fine during In Progress, to help the worker. They do not satisfy the gate.
- **Which head.** The preview runs on the head that enters the queue for the Staging place. A later merge from main or from the staging branch does not need new screenshots. A new code push sends the pull request back through the review, and then through the preview check again.
- **Until the preview site exists.** Until an app has its preview site and the swarm runs the preview check for it, the screenshots of a change in that app come from the staging site, when the Staging step deploys the change. They must show the real app. An isolated component page still does not count.
- **How to attach the image.** An image in the pull request description is an absolute `https` URL that GitHub shows. An agent with no browser uploads the image as a GitHub attachment, or pushes it to the `swarm-shots` branch. The gate accepts only these two forms. See [Attach an image with no browser](tooling.md#attach-an-image-with-no-browser).


## The gate at Staging entry

<!-- rule:review-staging-gate -->
<div class="rule-note" id="rule-review-staging-gate"><a class="rule-id" href="#rule-review-staging-gate">review-staging-gate</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/64" title="Reason">Reason #64</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/gatechecks.py#L134" title="Implementation">gatechecks.py:134</a></div>
<!-- /rule -->

<a id="the-gate-into-human-review"></a>

The coordinator runs this full gate one time, in the Staging place, after the smoke test and the staging redeploy. The command is `hr-gate`. The gate runs before the card leaves the Staging column for Human Review or Ready, and it is not run again when the card moves on. A pull request in Human Review or Ready must never conflict with main, or with any other pull request in Human Review. One pull request can be a stacked pull request (see [Stacked pull requests](workflow.md#stacked-pull-requests)). A card leaves Staging only when all these conditions are true on the current head. Check them in this sequence. Record the result before you move the card.

- The pull request merges cleanly into pre-staging: main plus every pull request in Human Review and in Ready. If it is a stacked pull request, its body starts with the stacked banner. If it conflicts with main or with a Human Review pull request, it does not pass. Its worker makes the next version branch. See [Next-version branches](workflow.md#next-version-branches).
- If the pull request is stacked, its base is open in Human Review or in Ready, or its base merged to main. A stacked pull request fails the gate when the manager agent or the human sent its base back or closed it.
- The card is a pull request. Issue cards never go in a flow column that holds pull requests.
- The pull request is not a draft. A gate check does not start on a draft. See [The Staging step](#the-staging-step).
- The pull request can merge into main. The gate uses the mergeable state that the forge reports. If the forge reports conflicts with the base of the pull request, this check fails. This is also true when a local merge-tree test shows no conflicts.
- No P1 or P2 findings or threads are open.
- The post-check of the coordinator passed on this head.
- A MinBot pass comment is present on this exact head. The gate does not use a `MinBot-passed` label. That label is retired.
- The Linux checks in GitHub Actions are green on this exact head, as [Tests and CI](#tests-and-ci) tells.
- The merged result passed the smoke test in pre-staging, and staging was redeployed from it and verified to serve the correct commit. A merge into the staging branch must not remove lines of the change. A card does not leave Staging until this is true.
- The pull request description tells where and how to see the change.
- Each change that a person can see, such as UI, rendered images, or generated video, has screenshots or frames in the pull request description. They come from the preview check of the real app, as [Screenshots from a preview of the real app](#screenshots-from-a-preview-of-the-real-app) tells. A screenshot of an isolated component page does not count. Existing screenshots count, also when they are from an older head. Do not take them again after a merge from main or from the staging branch. Generated media includes a side-by-side view with its reference, if there is a reference. If you are not sure whether a person can see a change, think that a person can see it.

The automation that moves cards must check each condition on this list. A condition that is written but not checked is not part of the gate.

### Checks that do not finish

<!-- rule:review-unfinished-checks -->
<div class="rule-note" id="rule-review-unfinished-checks"><a class="rule-id" href="#rule-review-unfinished-checks">review-unfinished-checks</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/321" title="Reason">Reason #321</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

A wait for a required check is not progress. A check is a stall when it did not start or did not finish in its usual run time plus a margin.

- On each scan, the coordinator looks at checks that wait in the queue and checks that run, not only failed checks. It records how long each one waited.
- When a required check is stuck, the coordinator starts a new run of the same check on the same head. It uses a manual run or the event that starts the check. It records that the old run was stuck.
- The gate reads only the newest run of each check on the current head. An older run that did not finish must not stop a newer run that passed. An older run that failed counts until a newer run passes.
- If a new run also does not start, the CI service is down. Tell the operator. Tell which cards wait on it.

If a condition fails later, for example after a new push or a late finding, the card goes back to In Progress.

When the automated review of the current head is clean, the coordinator immediately starts the post-check. If the post-check passes, the pull request waits for the Staging place. A change that a person can see first passes the preview check, which puts the screenshots in the pull request. Do not start a staging merge or a gate until the Staging place takes this pull request. Do not take the screenshots again. Screenshots that are already in the pull request count. The pull request cannot leave Staging until the Linux checks on that head are green.

A webhook event does not run the gate for a draft pull request, or for a pull request that waits in Auto Review for the Staging place. The hook makes those checks before it makes any API call. It also ignores repeated CI events for the same head. If a CI event is for the pull request that is currently in the Staging place, the event can continue that step. A CI event for a pull request that is already in Human Review or in Ready does not run the gate again. That pull request passed the gate on its head, and a new head sends the card back to In Progress. If the lock is busy, the event queues a rerun. The process that holds the lock drains that rerun before it exits.


## Human Review and Ready

<!-- rule:review-human-review-and-ready -->
<div class="rule-note" id="rule-review-human-review-and-ready"><a class="rule-id" href="#rule-review-human-review-and-ready">review-human-review-and-ready</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/212" title="Reason">Reason tangentswarm#212</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/readymerge.py#L305" title="Implementation">readymerge.py:305</a></div>
<!-- /rule -->

<a id="human-review"></a>
<a id="final-review"></a>
<a id="final-review-and-human-review"></a>

This rule is from 2026-12-05, 2:54 PM and 3:02 PM ET. It replaces the Final Review and Human Review rules of 2026-12-04 and the two-slot rules before them. The board rules are in [Staging-first review](workflow.md#staging-first-review).

Every finished pull request goes to staging first. After that, it goes to Ready, where the manager agent of the board reviews it on staging and merges it to main. A pull request goes to Human Review first only when it has the `human-review` label. That label also marks a design checkpoint in Triage: an issue with the label stays there until the human reviews the design and moves it to Backlog. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints). The tools copy the label from the issue onto the pull request, like `fast-track`. Most tickets do not have it, and those go through staging straight to Ready. Human Review is the implementation gate before Ready. It is a place where the pull request is already deployed on staging, so the human can test it there.

Michal clarified it on 2026-12-05 at 3:18 PM ET: "any issue that has been tagged with human review winds up there and goes there before it goes into ready." Every pull request whose issue or pull request carries the `human-review` label goes from staging to Human Review, and only then to Ready. This is true every time, with no exceptions and no cap on Human Review. The human moving the card to Ready is the approval. Only a pull request without the label takes the one-at-a-time path (staging, smoke test, the manager agent approves, merge to main). Several labeled pull requests can be in Human Review together. They are all on staging together, and they are kept conflict-free and current with main by the pre-merge rules.

The human approves a Human Review pull request by moving its card to Ready. He does not press merge. From Ready, the manager agent merges it. The approval removes the label: when the human moves the card from Human Review to Ready, the swarm removes the `human-review` label from the pull request and from every issue it closes. Later commits on the pull request, for example a merge from main or a fix, then go from Staging to Ready like any pull request without the label, with no second stop in Human Review. Only the human's own move removes the label. A move into Ready by the swarm removes nothing (tangentswarm#472). A production deploy still needs a clear decision from the human, except where a project already deploys automatically when main changes.

A comment alone does not move a ticket, except when it is the human's answer to an open question. When the human answers an open question, for example one in Needs Input, by commenting on the pull request or the issue himself, that comment is his answer. The coordinator must pick it up, act on it, and move the card on. It must not ask the same question again in chat, and it must not leave the card stuck. A comment that is not an answer does not move the card.

A comment from the human on a pull request in Human Review does not move the card. The human can come back later and add more comments. Only a column move by the human starts the next step from Human Review:

- Human Review to Ready means that the human approved the change. The swarm wakes the manager agent, which merges the change.

- Human Review to In Progress means that the human rejected the change. He writes the comment first, then moves the card, because the worker gets only the comments that were posted before the move. The coordinator sends them to the worker.

- Ready to In Progress means that the manager agent sent the change back. The coordinator sends the comments to the worker.

- Needs Input to In Progress means that the questions are answered. The coordinator sends the answers, and the worker continues the work. The coordinator makes this move when the human's comment is the answer, or when the human moves the card.

Automation must act directly on these column-move events.

The human must never wait. No slot has to open before a pull request can enter Human Review, and the human does not need to merge anything. Do not tell the human when Ready is empty.

When a card enters Ready, the swarm wakes the manager agent of that board. A card enters Ready in two ways: the cascade moves a pull request without the label there, or the human drags a `human-review` card there from Human Review. The second way runs no script of ours, so the trigger is the board event itself: a `projects_v2_item` event whose Status changed to Ready. The swarm makes a plain HTTP call to the webhook of the agent, with the repository, the pull request number, and the head SHA. There is no AI step in that call. Nothing runs while the column is quiet. Entering Human Review wakes nobody. If a card sits in Ready for more than 30 minutes with no merge and no send-back, the deterministic stall sweep wakes the manager agent again. See [Who the tools wake](tooling.md#who-the-tools-wake).

The manager agent reviews the change on staging and merges the head that was on staging, right away. For a parser, tree, or media change, it first checks that each row of the `## Variants` list has a test or a reason in the pull request body. If a row is not addressed, it moves the card back to In Progress and names the missing rows in a comment. If the head changed since the Staging step, the card goes back to In Progress. Bots merge to main. The human does not.

### Staging-first review flow

<a id="just-in-time-human-review-flow"></a>
<a id="just-in-time-review-flow"></a>

The rule is from 2026-12-05. The order of work is: a pull request passes the review and the tests, goes through the Staging place, and then waits in Ready or Human Review. The full checks run one time, in the Staging place. After a merge to main, the swarm puts the new main onto the staging server promptly, together with the pull requests in Human Review and in Ready, and re-updates the Human Review pull requests against the new main so they stay ready to merge cleanly. See [After a merge to main](#after-a-merge-to-main).

#### Columns and limits

<!-- rule:review-columns-limits -->
<div class="rule-note" id="rule-review-columns-limits"><a class="rule-id" href="#rule-review-columns-limits">review-columns-limits</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/56" title="Reason">Reason #56</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

1. **Auto Review** holds the finished pull requests that wait for the Staging place. A pull request waits there when its automated review of the current head is clean, a MinBot pass comment names the head, the post-check passed, and, for a change that a person can see, the preview check passed. Finished work queues here, because a merge is easier than a first implementation. The queue order is:
   1. The one active fast-track pull request. See [Fast track](#fast-track).
   2. Then pull requests with a milestone, ordered by the milestone.
   3. Then the lowest pull request number.
2. **Staging** holds zero or one pull request. It is the Staging place. See [The Staging step](#the-staging-step).
3. **Human Review** has no cap. It holds each staged pull request that has the `human-review` label and waits on the human. Each one is merged into pre-staging with main, with every other pull request in Human Review, and with every pull request in Ready, and must never conflict with them.
4. **Ready** holds the staged pull requests that wait on the manager agent. At most one pull request without the `human-review` label is in Staging or Ready at a time. A pull request that the human approved can also be in Ready. The manager agent merges it before it takes anything else.
5. In Progress does not change. Workers build, and the automated reviewer reviews, in parallel. Only the Staging step is serial.

#### Fast track

<!-- rule:review-fast-track -->
<div class="rule-note" id="rule-review-fast-track"><a class="rule-id" href="#rule-review-fast-track">review-fast-track</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/60" title="Reason">Reason #60</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/board.py#L249" title="Implementation">board.py:249</a></div>
<!-- /rule -->

This rule, from 2026-11-13, records the maintainer decision on the fast-track proposal. The 2026-12-05 flow changes where it applies.

The highest priority is always to keep the flow moving. Finished work queues in Auto Review for the Staging place. Steady flow matters more than speed.

Within that, high-priority tickets and a fast-track pull request go first. It may jump the queue at every step: launch, automated review, the coordinator check, the queue for the Staging place, and the manager agent review in Ready. Fast tracks are rare.

When the swarm picks between boards, tickets on the methodology board (Project 6) come before fast-track tickets on the other boards. A methodology ticket is not fast-track automatically. See [Stop the line: the methodology board comes first](workflow.md#stop-the-line-the-methodology-board-comes-first).

##### How to mark it

- The maintainer adds the `fast-track` label to the issue. The pull request inherits the label, as in [Milestones and labels](workflow.md#milestones-and-labels). The tools copy it when the pull request opens, and again when the issue is edited. A sweep backfills existing pull requests that are missing it.
- Only the maintainer adds or removes the label. One exception: the swarm removes the `human-review` label when the human approves the pull request by moving its card from Human Review to Ready (tangentswarm#472). Bots must not invent labels. They may copy an inherited label, such as `fast-track` or `human-review`, from the issue. The manager agent adds `human-review` to an issue only as the maintainer decided, as [Human Review and Ready](#human-review-and-ready) tells. They must not add a `MinBot-passed` or `swarm` label.
- Several tickets may carry the label at the same time. Only one of them runs through the fast track at a time. That ticket is the active fast-track ticket.
- The other labeled tickets wait. They start, one at a time, in the order in which they received the label. The next one becomes active when the current one reaches Ready or Human Review, when the current one is canceled before it reaches those columns, or when the maintainer removes the `fast-track` label from the current one.
- The tools remove the label when the pull request merges or is canceled. If that ticket was still the active one and it had not yet reached Ready or Human Review, the next labeled ticket becomes active.

##### What the active ticket gets

1. **Launch.** Its coding agent starts at once, before any other backlog launch on its board. Across boards, methodology tickets still go first. See [Stop the line: the methodology board comes first](workflow.md#stop-the-line-the-methodology-board-comes-first).
2. **Review.** The automated reviewer, the coordinator check, and the preview check take it first in their queues.
3. **The Staging place.** It takes the next free Staging place, ahead of the other waiting pull requests. A run that is already going does not stop. The new run waits for the shared lock, like every other operation. If the fast-track pull request has no `human-review` label, it also takes the next turn on the AI path.
4. **Ready.** The manager agent reviews it first.

##### What it may skip

Nothing. It must pass every step:

- The automated review
- The coordinator check
- CI
- The preview check, and its screenshots of the real app
- The smoke test and the deploy to staging
- Screenshots and the "where to see it" section in the pull request body
- Every condition of the gate at Staging entry

If it fails a step, it goes back to In Progress with its label still in place. When it is clean again, it stays first in line if it is still the active fast-track ticket.

##### Visibility

The status output shows the fast-track card clearly, including how long it has been on fast track.

#### The Staging step

<!-- rule:review-staging-step -->
<div class="rule-note" id="rule-review-staging-step"><a class="rule-id" href="#rule-review-staging-step">review-staging-step</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/65" title="Reason">Reason #65</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/stagingplace.py#L1" title="Implementation">stagingplace.py:1</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/gatelock.py#L114" title="Implementation">gatelock.py:114</a></div>
<!-- /rule -->

<a id="the-pull-into-staging"></a>
<a id="one-gate-or-merge-at-a-time"></a>

Only one process can merge into pre-staging, redeploy staging, or run the gate at a time. This applies to every caller, including the event hook, the `swarm-promoted` poll, and helper agents.

These operations share one lock:

- A Staging step: the merge into pre-staging, the smoke test, the staging redeploy, and the gate (the conditions in [The gate at Staging entry](#the-gate-at-staging-entry)).
- A rebuild of staging after a merge to main.

The lock file is `~/.cache/swarm-serial.lock`. A caller that finds the lock busy queues a rerun. The process that holds the lock drains every queued rerun before it exits.

Gate operations skip draft pull requests and pull requests that still wait in Auto Review. Do not start a gate check on a draft. Leave the card where it is.

This lock does not stop the manager agent from a merge to main from Ready, or the human from testing the cards in Human Review.

The steps for the one pull request in the Staging place are in [The Staging place](workflow.md#the-staging-place): the tests on the head, the merge into pre-staging, the smoke test, the redeploy, the gate, and the move out. This is the only place where the expensive steps happen. Do not merge, deploy, or gate any other pull request, except the follow-up evidence case in [Blocked work](workflow.md#blocked-work). A cheap `git merge-tree` check, cached per head SHA, may run on waiting pull requests to find the conflicts early.

##### The cascade

<a id="the-just-in-time-cascade"></a>

This rule is from 2026-12-05. It replaces the just-in-time cascade of 2026-11-14. The goal is flow: no card waits for a person or a slot.

One event that frees the Staging place or Ready, such as a pull request that leaves Staging, a pull request merged or sent back from Ready, or a card that leaves Human Review, runs through the whole chain in one serial pass. The process holds the shared lock for the whole cascade. The command is `~/bin/swarm-advance --cascade`.

In that one run:

1. If main moved, build the new staging in pre-staging: the new main plus every pull request in Human Review and in Ready, and the pull request that is in the Staging place, if one waits there (for example in a [screenshot wait](#screenshot-waits)). Never rebuild staging without that pull request while its card is in Staging. Smoke test it, then redeploy staging. See [Pre-staging and the staging redeploy](#pre-staging-and-the-staging-redeploy).
2. Re-update the pull requests in Human Review against the new main. A pull request that no longer merges cleanly goes to In Progress with a merge-main relay.
3. If the Staging place is free, take the next pull request in the queue of Auto Review. A pull request without the `human-review` label is taken only when no other pull request without that label is in Staging or in Ready. If the pull request does not merge cleanly, try the next one.
4. The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet. See [Coding agent slots](#coding-agent-slots).

Never rebase or rework a pull request just to fill the Staging place. If a pull request does not merge cleanly, its worker makes the next version branch. See [Next-version branches](workflow.md#next-version-branches).

#### Pre-staging and the staging redeploy

<!-- rule:review-pre-staging -->
<div class="rule-note" id="rule-review-pre-staging"><a class="rule-id" href="#rule-review-pre-staging">review-pre-staging</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/209" title="Reason">Reason tangentswarm#209</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/prestaging.py#L648" title="Implementation">prestaging.py:648</a></div>
<!-- /rule -->

This rule is from 2026-12-05, 3:02 PM ET. The maintainer said: "we can't take down the staging server ... we have a mock staging area where we make sure all that works, and then redeploy staging", and "we don't introduce a lag". The place where it is built is decided in [tangentswarm #121](https://github.com/tangentcode/tangentswarm/issues/121): it is the build host, tcode.

- **Pre-staging.** A separate checkout of the staging branch, on its own port. It is built as: current main, then every pull request in Human Review and in Ready, then the one pull request in the Staging place. The merges refuse on a conflict or on conflict markers.
- **Smoke test.** A quick check of the merged result in pre-staging, before every staging deploy. It checks that the build works, that the app starts, and that the main pages and the login respond. The manager agent of the board decides what is in the check for its product. It must be quick. A failure drops or blocks the pull request that caused it: the card goes to In Progress with the failure, and pre-staging is built again without it.
- **The redeploy.** Only a pre-staging that passed the smoke test is deployed to staging, as a fast swap. The staging server is never stopped for a build, so it never goes down and never lags. The swarm confirms the served `.deploy-sha` after the swap.
- **A rejected pull request.** A rejected pull request may stay on staging for a short time, until the next rebuild, as long as it breaks nothing. It cannot break anything, because it passed the Staging step.
- **After a merge to main.** The swarm builds a new pre-staging from the new main, the pull requests in Human Review and in Ready, and the pull request that waits in the Staging place, smoke tests it, and redeploys staging.

The code is [tangentswarm #209](https://github.com/tangentcode/tangentswarm/issues/209).

##### Screenshot waits

<!-- rule:review-screenshot-waits -->
<div class="rule-note" id="rule-review-screenshot-waits"><a class="rule-id" href="#rule-review-screenshot-waits">review-screenshot-waits</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/82" title="Reason">Reason #82</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

This rule is from the incident of 2026-11-15 ([issue #82](https://github.com/tangentcode/methodology/issues/82)). Until an app has its preview site, the worker takes the screenshots of a change from staging, after the Staging step deploys it. See [Screenshots from a preview of the real app](#screenshots-from-a-preview-of-the-real-app). Thus a gate that fails only on condition 7a (no screenshots) is a wait, not a failure:

- The pull request stays in pre-staging and on staging, and the card stays in Staging. Do not move the card to In Progress.
- The coordinator gives the screenshot job to the worker of the pull request. The worker edits only the body of the pull request.
- When the body has the screenshots, the gate runs again on the same head. If it passes, the card leaves Staging.
- A new head ends the wait. The pull request goes back through the review.
- While a pull request waits for screenshots, the Staging place is not free for a pull request without the `human-review` label, because the AI path goes one at a time.

A gate that fails on any other condition is a failure. Build the previous staging in pre-staging again without the pull request, and move the card to In Progress.

#### After a merge to main

<!-- rule:review-after-main-merge -->
<div class="rule-note" id="rule-review-after-main-merge"><a class="rule-id" href="#rule-review-after-main-merge">review-after-main-merge</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/64" title="Reason">Reason #64</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/promoted.py#L873" title="Implementation">promoted.py:873</a></div>
<!-- /rule -->

This rule is from 2026-11-17 ([issue #64](https://github.com/tangentcode/methodology/issues/64)). It was updated on 2026-12-04 and on 2026-12-05. Every merge to main, including a merge by the manager agent from Ready, must get onto the staging server promptly. The staging server must always reflect current main plus the pull requests in Human Review and in Ready, and the pull request in the Staging place. After each merge, the coordinator re-updates the pull requests in Human Review against the new main so they stay ready to merge cleanly. Do not run the full gate again on those pull requests if only main changed.

- Use a local `git merge-tree` check, cached per main SHA and head SHA, and then update each Human Review pull request that still merges cleanly so that it includes the new main. Keep the card in its column. Send it no relay.
- A pull request that conflicts goes to In Progress. Send a merge-main relay to its worker only. The worker merges main into the branch, with a merge commit and not a rebase, and fixes the conflict, or makes the next version branch. The new head then goes through the normal loop again, and through the Staging place again.

#### API budget

<!-- rule:review-api-budget -->
<div class="rule-note" id="rule-review-api-budget"><a class="rule-id" href="#rule-review-api-budget">review-api-budget</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/56" title="Reason">Reason #56</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The event hook must make these checks before it makes any API call:

- Skip draft pull requests.
- Skip pull requests that wait in Auto Review for the Staging place.
- Ignore repeated CI events for the same head.

The hook uses the API quota of the bot app. It falls back to the human account only when the app quota fails.

#### Coding agent slots

<!-- rule:review-agent-slots -->
<div class="rule-note" id="rule-review-agent-slots"><a class="rule-id" href="#rule-review-agent-slots">review-agent-slots</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/70" title="Reason">Reason #70</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/slots.py#L184" title="Implementation">slots.py:184</a></div>
<!-- /rule -->

This rule, from 2026-11-14 8:43 PM ET, sets how coding agents start and stop. The 2026-12-05 flow changes where the finished work waits. The 2026-12-05, 9:24 PM ET rule says when a finished agent's session is parked: when its card leaves In Progress. See [Park a worker session](workflow.md#park-a-worker-session).

Of the usual 5 to 8 running coding agents, 3 to 4 always do first implementations of Active issues, on independent branches. Do not stop those agents to free a slot. Finished pull requests queue in Auto Review for the Staging place, because a merge is easier than a first implementation.

The other 2 to 3 slots are reserved for revival of agents that must rework a change.

When a pull request is finished and its card leaves In Progress, the swarm parks the worker session at once. Its tmux window, its saved session, its branch, and its worktree stay, so a reserved slot can start the agent again with feedback. Then the next Active issue starts, in a new-work slot.

The same applies to each idle agent (rule from 2026-11-15 4:40 AM ET). An agent whose pull request is in Auto Review, Needs Input, Staging, Human Review, or Ready, or that has no work, is closed with `/exit`. The board event is the step that parks it. A 5-minute idle timer is only a backup. Close the agent, not the tmux window. Never kill the window or its processes for this. A parked session does not take a slot and does not count toward the Claude cap. For stall and sanity checks, a parked session that can be resumed counts as a live worker. Only an In Progress pull request with no live process and no parked session is an orphan. Resume the session before any relay, and before or when the card moves back to In Progress, in the same window with `claude --resume <session>` or `claude --continue`. See [Park a worker session](workflow.md#park-a-worker-session) and [Close idle agents with /exit](working-agreements.md#close-idle-agents-with-exit).

If the maintainer marks a pull request urgent, that pull request becomes the next one in the Staging place.

The next new-work coding agent starts whenever fewer than 3 new-work agents are running and an Active issue has no pull request yet.

Do not take a revival slot for new work. Do not stop a first-implementation agent to free a slot.

#### Work in progress

<!-- rule:review-wip -->
<div class="rule-note" id="rule-review-wip"><a class="rule-id" href="#rule-review-wip">review-wip</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/56" title="Reason">Reason #56</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Keep 3 to 4 first-implementation agents running. Use the reserved slots for rework. New-work launches follow [Coding agent slots](#coding-agent-slots).
