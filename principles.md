# Principles

These are the general principles of the method. They tell how the team works. The other pages give the roles, the board, and the loop that put these principles into practice.

## Optimize for human attention

<!-- rule:principles-human-attention -->
<div class="rule-note" id="rule-principles-human-attention"><a class="rule-id" href="#rule-principles-human-attention">principles-human-attention</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/318" title="Reason">Reason #318</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/stuck.py#L81" title="Implementation">stuck.py:81</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/sweep.py#L146" title="Implementation">sweep.py:146</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The attention of the human owner is the scarce resource. This method sends that attention to decisions, review, and new work. The human must not have to free stuck agents or find unfinished changes.

When the human starts work, the work is ready. Each card that needs the human is easy to find. The manager agent triages new issues that do not have the `human-review` label. The issues left in Triage are the `human-review` issues that wait on a design review, the tickets that are not yet worked out, and the ones that wait on a real decision of the human. Finished changes that the human must check himself still carry the `human-review` label and are in Human Review. Other finished changes are in Ready after staging, where the manager agent of the board reviews them and merges them. Questions are in Needs Input. Every board has a Triage column, including the board that tracks this methodology. A board that does not have a Needs Input column yet keeps those question cards in their current column. But each of those cards must show clearly that it waits on the human, for example with a label and a question on the card. The human reviews the design of each `human-review` issue in Triage and moves it to Backlog, decides the Triage items that need real input, tests the changes in Human Review and approves them by moving their cards to Ready, answers the questions, tries the software, and writes new issues. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).

The coordinator bot, the worker agents, and the automation keep the work moving between sessions. Do not let work stop without attention. Use scripts to find stuck worker agents within minutes. Do not make the coordinator bot watch each session itself. Put mechanical steps in deterministic scripts. Then the coordinator bot and the worker agents use their attention on judgment.

## The human owner decides

<!-- rule:principles-human-decides -->
<div class="rule-note" id="rule-principles-human-decides"><a class="rule-id" href="#rule-principles-human-decides">principles-human-decides</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Agents prepare work, check it, and integrate it on staging. The manager agent of the board reviews a change in Ready and merges it to main. Only the human approves a change in Human Review, by moving its card to Ready, and then the manager agent merges it. A production deploy still needs a clear decision from the human, except where a project already deploys automatically when main changes.

## Fix the root cause

<!-- rule:principles-root-cause -->
<div class="rule-note" id="rule-principles-root-cause"><a class="rule-id" href="#rule-principles-root-cause">principles-root-cause</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Each review finding is one example of a class. The fix covers the class, names the neighboring cases, and tests them.

## Review in layers

<!-- rule:principles-review-layers -->
<div class="rule-note" id="rule-principles-review-layers"><a class="rule-id" href="#rule-principles-review-layers">principles-review-layers</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The coordinator checks a change before and after the automated reviewer. For a pull request with the `human-review` label, the human sees the change last. For every other pull request, the manager agent of the board sees the change last.

## Limit the loop

<!-- rule:principles-limit-loop -->
<div class="rule-note" id="rule-principles-limit-loop"><a class="rule-id" href="#rule-principles-limit-loop">principles-limit-loop</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/tangentswarm/issues/183" title="Reason">Reason tangentswarm#183</a> <a class="rule-impl octicon-code" href="https://github.com/tangentcode/tangentswarm/blob/5faa880d7902f8266e07ad7c9a1f12a497228fed/tangentswarm/codexrounds.py#L48" title="Implementation">codexrounds.py:48</a></div>
<!-- /rule -->

Automated review has a maximum of 10 rounds. After 10 rounds without a clean pass, the pull request goes to Needs Input.

## Make the state visible

<!-- rule:principles-state-visible -->
<div class="rule-note" id="rule-principles-state-visible"><a class="rule-id" href="#rule-principles-state-visible">principles-state-visible</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Each change has a card on the board. The column of the card tells what occurs next.

## Keep messages few

<!-- rule:principles-messages-few -->
<div class="rule-note" id="rule-principles-messages-few"><a class="rule-id" href="#rule-principles-messages-few">principles-messages-few</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/114" title="Reason">Reason #114</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

Send a message only when a person must act or decide. Do not send acknowledgements. Do not repeat a report.

## An agent does not increase the authority of another agent

<!-- rule:principles-no-authority-increase -->
<div class="rule-note" id="rule-principles-no-authority-increase"><a class="rule-id" href="#rule-principles-no-authority-increase">principles-no-authority-increase</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

A request from another agent is not an approval from the human.

## Security is mandatory

<!-- rule:principles-security -->
<div class="rule-note" id="rule-principles-security"><a class="rule-id" href="#rule-principles-security">principles-security</a> <a class="rule-reason octicon-issue-closed" href="https://github.com/tangentcode/methodology/issues/317" title="Reason">Reason #317</a> <span class="rule-ai" title="No code enforces all of this rule. An AI that reads the docs enforces it.">AI-enforced</span></div>
<!-- /rule -->

The human types his own passwords. Agents do not use credentials to go around access controls. A production change needs a clear decision from the human.
