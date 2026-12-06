# Principles

These are the general principles of the method. They tell how the team works. The other pages give the roles, the board, and the loop that put these principles into practice.

## Optimize for human attention

The attention of the human owner is the scarce resource. This method sends that attention to decisions, review, and new work. The human must not have to free stuck agents or find unfinished changes.

When the human starts work, the work is ready. Each card that needs the human is easy to find. The manager agent triages new issues that do not have the `human-review` label. The issues left in Triage are the `human-review` issues that wait on a design review, the tickets that are not yet worked out, and the ones that wait on a real decision of the human. Finished changes that the human must check himself still carry the `human-review` label and are in Human Review. Other finished changes are in Ready after staging, where the manager agent of the board reviews them and merges them. Questions are in Needs Input. Every board has a Triage column, including the board that tracks this methodology. A board that does not have a Needs Input column yet keeps those question cards in their current column. But each of those cards must show clearly that it waits on the human, for example with a label and a question on the card. The human reviews the design of each `human-review` issue in Triage and moves it to Backlog, decides the Triage items that need real input, tests the changes in Human Review and approves them by moving their cards to Ready, answers the questions, tries the software, and writes new issues. See [The human-review label: two checkpoints](workflow.md#the-human-review-label-two-checkpoints).

The coordinator bot, the worker agents, and the automation keep the work moving between sessions. Do not let work stop without attention. Use scripts to find stuck worker agents within minutes. Do not make the coordinator bot watch each session itself. Put mechanical steps in deterministic scripts. Then the coordinator bot and the worker agents use their attention on judgment.

## The human owner decides

Agents prepare work, check it, and integrate it on staging. The manager agent of the board reviews a change in Ready and merges it to main. Only the human approves a change in Human Review, by moving its card to Ready, and then the manager agent merges it. A production deploy still needs a clear decision from the human, except where a project already deploys automatically when main changes.

## Fix the root cause

Each review finding is one example of a class. The fix covers the class, names the neighboring cases, and tests them.

## Review in layers

The coordinator checks a change before and after the automated reviewer. For a pull request with the `human-review` label, the human sees the change last. For every other pull request, the manager agent of the board sees the change last.

## Limit the loop

Automated review has a maximum of 10 rounds. After 10 rounds without a clean pass, the pull request goes to Needs Input.

## Make the state visible

Each change has a card on the board. The column of the card tells what occurs next.

## Keep messages few

Send a message only when a person must act or decide. Do not send acknowledgements. Do not repeat a report.

## An agent does not increase the authority of another agent

A request from another agent is not an approval from the human.

## Security is mandatory

The human types his own passwords. Agents do not use credentials to go around access controls. A production change needs a clear decision from the human.
