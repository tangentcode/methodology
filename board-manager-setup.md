# Set up a manager bot for a board

This page is a setup checklist. Use it when you give a board to a new [manager agent](roles.md#manager-agent): the AI agent that owns the product decisions for one board, triages it, and merges its finished work. Each item tells you what to set up, why the item is necessary, how to verify it, and the known failure when it is missing.

The checklist assumes that a coordinator (the swarm tools) already runs the loop on the host. See [tooling.md](tooling.md). For the first setup of a repository and a board, do [adopting.md](adopting.md) first. Then do this page.

The examples come from the original team. In that team, MethBot is the manager agent of the methodology board (Project 6). swarmbot and MinBot run the platform board (Project 4). ImplishBot is the manager agent of the Implish board (Project 5). The swarm tools are in the `tangentcode/tangentswarm` repository. Their private config is in `~/.config/tangentswarm/` on the coordinator host. Your names, paths, and board numbers will be different. Keep the shape.

## How to use this checklist

- Do the sections in sequence. A later item can need an earlier one.
- Mark an item only after its "Verify" step passed. A file that exists is not a verified hook.
- Write each gap that you find as a ticket on the board of the swarm tools. Do not fix a shared tool by hand on the host.
- Run the [smoke test](#9-verify-the-board-end-to-end) at the end, and again after each change to the hooks.

## 1. The board

- [ ] **The columns.** A single-select Status field with these options, in this sequence: Inbox, Triage, Discuss, Backlog, Active, In Progress, Auto Review, Staging, Human Review, Ready, Done, Needs Input, Parked, Deferred, and Canceled.
  - Why: each column tells what occurs next to a card. The tools read the column to decide what to do. The manager agent reads it to find its work.
  - Verify: list the options of the Status field (for example `gh project field-list N --owner ORG`). Compare them with the table below.
  - If missing: a tool that tries to move a card to a missing column fails. For example, a board with no Parked column cannot hold a card in Parked, and a sweep that expects it reports an error.

  | Column | Meaning |
  |---|---|
  | Inbox | Out of the flow for now, or a new ticket from a customer |
  | Triage | New issues. The manager agent triages each one that does not have the `human-review` label |
  | Discuss | Issues that need thought or a conversation before Backlog |
  | Backlog | Approved issues that wait for a worker |
  | Active | Issues that a worker builds now. Each one has one open pull request in a flow column |
  | In Progress | Draft pull requests that a worker changes now |
  | Auto Review | Ready pull requests under automated review, then waiting for the Staging place |
  | Staging | The Staging place: zero or one pull request that the swarm puts on staging now (formerly Pending) |
  | Human Review | Staged pull requests with the `human-review` label. Only the human moves them out |
  | Ready | Staged pull requests that wait for the manager agent to review and merge them |
  | Done | Merged pull requests and their closed issues |
  | Needs Input | Draft pull requests that wait on an answer from a person |
  | Parked | Draft pull requests with real work that the team decided not to merge yet |
  | Deferred | Work that the team put off on purpose. Issues and draft pull requests wait here until a person moves them back. It is not a step in the loop |
  | Canceled | Closed pull requests that did not merge, and issues closed as not planned |

  See [Board columns](workflow.md#board-columns) for the full rules of each column.

- [ ] **The column order.** The columns are in the order in which a card moves through the workflow, from left to right. The side states are together after Done. Keep this order each time you add, rename, or remove a column. See [Keep the columns in progression order](workflow.md#keep-the-columns-in-progression-order).
  - Why: a person reads the board from left to right. A column in the wrong place shows a path that no card takes.
  - Verify: compare the order of the Status options, and of each board view (for example the Kanban view and the Table view of the swarm), with the table above.
  - If missing: a new column stays where the tool put it. In the original team, Ready was before Merging. See [tangentswarm #892](https://github.com/tangentcode/tangentswarm/issues/892).

- [ ] **The option ids in the config.** The swarm config maps each column to its option id. Tools match a column by its id, not by its name.
  - Why: a person can rename a column. The id does not change, so no card loses its status. The Staging column kept the option id of Pending for this reason.
  - Verify: for each column in the config, the id is the id that the board shows for that name.
  - If missing: a move to a column with no mapped id fails, or the card goes to a wrong column.

- [ ] **Columns that the automation must never touch.** The Backlog fill, the idle sweep, and every launch skip cards in Deferred, Parked, and Discuss. They do not start a worker for such a card, and they do not move it.
  - Why: a person put the card there on purpose. A worker on a deferred pull request does work that nobody asked for now. Its handoff finds no next step, so the worker never finishes.
  - Verify: put a draft pull request with no worker in each of the three columns. Run the idle sweep in dry-run mode (for example `swarm-sweep`). It must not list them.
  - If missing: in the original team, the idle sweep started workers on six platform pull requests in Deferred. The workers pushed and stopped again and again, and the pane watcher filed one incident for each. See [tangentswarm #404](https://github.com/tangentcode/tangentswarm/issues/404).

- [ ] **Labels.** Each repository on the board has the labels `human-review`, `fast-track`, `slow-track`, `parked`, and `blocked`.
  - Why: the tools read these labels to route and to hold work. `human-review` sends a pull request to Human Review after Staging. `fast-track` puts a ticket first in each queue. `slow-track` keeps a ticket in Backlog until the token reset window. `parked` holds a card. `blocked` holds a merge until a named blocker lands. Do not make a `tracking` label: umbrella issues are not used (see [Umbrella and tracking issues](workflow.md#umbrella-and-tracking-issues)). See [Make labels](adopting.md#3-make-labels).
  - Verify: `gh label list -R OWNER/REPO` on each repository of the board.
  - If missing: a person cannot mark a ticket, or a bot invents a label with a different spelling that no tool reads.

- [ ] **The Agent field and the `cloud` label.** The board has a single-select field named Agent, with the values `claude`, `codex`, and `gemini`. Each repository on a board that uses cloud workers has the `cloud` label. The swarmbot and the board bots add the field after the rule is agreed.
  - Why: the Backlog pull and the launch read the field and the label to pick which agent works a card, and whether it runs in that agent's vendor cloud or in a local tmux worker on tcode. An empty field means the board default, Claude on tcode. See [The Agent field and the cloud label](workflow.md#the-agent-field-and-the-cloud-label).
  - Verify: `gh project field-list N --owner ORG` shows the Agent field with those three values. `gh label list -R OWNER/REPO` shows `cloud` where cloud workers are used. A Backlog card with the `cloud` label, or with Agent set to `codex` or `gemini`, does not get a local Claude worker.
  - If missing: local pickup starts a local Claude worker on a card that was meant for another agent or for the cloud. The first such card is [tangentproofs/laptop #88](https://github.com/tangentproofs/laptop/issues/88).

- [ ] **Blocking between tickets.** A ticket that waits for another ticket uses the native "Blocked by" relationship of GitHub issues, not "Depends on #N" text.
  - Why: the tools read the relationship through the API before they start a worker. They do not read free text.
  - Verify: add a "Blocked by" link to a Backlog issue. The fill must skip it until the blocker closes.
  - If missing: a worker starts on a ticket before its blocker merges and builds on code that is not there yet.

## 2. The swarm config

The swarm reads one private config file on the coordinator host. In the original team it is `~/.config/tangentswarm/config.toml`. A copy with placeholders ships with the swarm tools as `config.example.toml`. The long-running services read the config only when they start, so restart them after a change.

- [ ] **A board entry.** One `[[boards]]` entry for the board: the board number, its node id, the id of its Status field, the repositories on the board, and its column option ids. Optional keys: the board owner, the flow (`swarm` or `manager`), the window code and the test command for each repository, and the base branch.
  - Why: the swarm acts only on the boards that the config names. A repository that is not in the list gets no launch, no handoff, and no merge.
  - Verify: the swarm status command, or the board cache, shows the board and its cards.
  - If missing: the cards sit with no tool to move them. A worker that reports done gets no merge.

  Example from the original team (ids removed):

  ```toml
  [[boards]]
  number = 6
  id = "PVT_..."
  status_field = "PVTSSF_..."
  repos = ["tangentcode/tangentswarm", "tangentcode/methodology", "tangentcode/minbot"]
  staging = false
  hold_merge = ["tangentcode/minbot"]
  # owner_bot = { name = "...", url_file = "...", key_file = "..." }
  ```

- [ ] **The manager hook in the config.** The `owner_bot` key of the board entry names the manager agent and the two files that hold its hook URL and its key. A per-repository owner map (`[needs_input.owners]`) can send the questions of one repository to a different bot.
  - Why: the swarm reads the URL and the key from these files at call time. The key never goes into the config or a log.
  - Verify: the files exist, they are readable only by the swarm user (mode 600), and the [smoke test](#9-verify-the-board-end-to-end) makes the hook fire.
  - If missing: with no `owner_bot`, a `swarm` board wakes the default manager hook, and a `manager` board wakes nobody. See [Hooks into the manager bot](#4-hooks-into-the-manager-bot).

- [ ] **The worker cap.** One cap on the number of live workers, shared by all boards that run the swarm flow, with memory and load as the dynamic gate.
  - Why: each worker uses memory and tokens. A full host stops every worker, not only the new one.
  - Verify: the launch log shows a held start with its reason in plain words when the host is full.
  - If missing: the host runs out of memory. See the lesson [Do not run full test suites on the shared build machine](README.md#2026-11-07-do-not-run-full-test-suites-on-the-shared-build-machine).

  Example: the original team uses a cap of 10 workers (`SWARM_P6_LIVE_TARGET`). A start is held when free memory or the load per core is too low.

- [ ] **Holds.** A way to stop new work without a restart: a never-start list of tickets, and a start hold for a whole board.
  - Why: the human or the manager agent sometimes must stop a ticket, or all starts on a board, at once. A hold that needs a service restart is too slow.
  - Verify: put a test ticket on the never-start list, or turn the start hold on. The fill must not start it.
  - If missing: the fill starts work that a person told it to stop.

  Example: the original team has a never-start list (`SWARM_NEVER_START`, and the `parked` label that the running fill reads with no restart) and a start hold file for the platform board (`~/.config/tangentswarm/platform-start.hold`). A file next to the config records the reason for each hold.

- [ ] **The staging site, or none.** Set `staging = true` and name the staging site when the board has one. Set `staging = false` when it does not.
  - Why: with no staging site, the Staging step is skipped. The automated pass then sends a `human-review` pull request to Human Review and any other pull request to Ready.
  - Verify: a clean pull request goes to the column that the rule names.
  - If missing: a board with no staging site that says `staging = true` waits for a deploy that never comes.

- [ ] **Merge holds.** A list of repositories that no tool may merge (`hold_merge`).
  - Why: a merge to some repositories deploys at once, for example the code of a bot. The human merges those by hand.
  - Verify: a done report on such a repository gets an exception with the reason `hold_merge`, and no merge.
  - If missing: a tool merges and deploys a change that the human did not approve.

- [ ] **Local deploys on merge, or none.** For each repository that deploys when main changes, one entry in `[deploy_on_merge]` names its systemd unit on the coordinator host. A repository that does not deploy on merge has no entry. Do not add a GitHub Actions deploy workflow. See [Swarm-triggered local deploys](tooling.md#swarm-triggered-local-deploys).
  - Why: the swarm starts the unit after each merge, and its reconcile pass catches a missed webhook. A local unit costs no Actions credits and no AI tokens.
  - Verify: `swarm-repo-deploy config` shows the entry. Merge a test change. `swarm-repo-deploy log` shows a start for the merged sha, and the host serves that sha.
  - If missing: main and the deployed site drift apart. Or a bot adds a GitHub Actions deploy workflow that costs credits and holds a deploy credential in GitHub.

  Example (the unit name is an example):

  ```toml
  [deploy_on_merge]
  "tangentcode/implish" = { unit = "deploy-hook-reconcile.service", scope = "system" }
  ```

## 3. GitHub access

- [ ] **A GitHub App installation.** Install a GitHub App for the swarm on the organization or user that owns the board and the repositories. Give it these permissions: organization Projects read and write, Issues read and write, Pull requests read and write, Contents read and write (a merge writes to the branch), and Checks and Actions read (to read CI results).
  - Why: the tools act as the App, so they use the App's own API quota. Their actions show as the bot, not as the human.
  - Verify: the App can move a card, comment on an issue, and merge a test pull request on a scratch repository.
  - If missing: the tools use the human's personal token for everything. They then share the human's quota and act in his name.

- [ ] **The webhook and its secret.** Send the GitHub events of each repository, and the `projects_v2_item` events of the organization, to the swarm's webhook receiver. Sign them with a secret. Store the secret in a file that only the swarm user can read.
  - Why: the events start the tools. A card move by the human runs no script of the team, so only the `projects_v2_item` event tells the swarm that the human approved a change. The receiver rejects a delivery whose signature does not match.
  - Verify: the delivery log of the webhook on GitHub shows `200` responses. The receiver log shows the matching event.
  - If missing: the human moves a card to Ready, and nobody wakes the manager agent. In the original team, two platform pull requests sat unreviewed for this reason. A missing or wrong secret makes the receiver reject every delivery.

  Example: the receiver reads `~/.config/tangentswarm/webhook-secret`. The config lists the secret files under `[webhook] secret_files`. Any one may match.

- [ ] **The rate-limit budget.** Know which quota each call uses, and what occurs when it is empty.
  - Why: GitHub limits the REST and the GraphQL API per account. The App has its own quota. Each person's token has its own quota, shared by every tool that uses that token. Board reads use GraphQL, which costs more than a simple REST read.
  - Verify: the tool logs show the App token first, a logged fallback to the human's token only when the App quota fails, and a wait for the reset time when both are empty. A card move that hits a limit is tried again after a delay.
  - If missing: one busy tool empties the human's quota, and every other tool on that account fails at the same time. A tool that does not wait for the reset fails in the middle of a run and leaves a card in a wrong column.

  Example: in the original team, the GraphQL quota of the human's account (`tangentstorm`) is shared by the human, the tools that fall back to it, and the review requests that must come from a person. The swarm uses REST where it can (for example to read "Blocked by" links), caches the board, and retries a rate-limited card move after 30, 60, 120, and 240 seconds. See [API budget](tooling.md#api-budget).

## 4. Hooks into the manager bot

A hook is a webhook routine of the manager bot: a URL that the bot's host runs when it gets a POST. The swarm server sends the POST with a key or a signature. The bot then runs one turn with the event as its prompt. Each hook costs AI tokens on each call. So a hook must carry only the events that need judgment. See [Token budget](#8-token-budget).

- [ ] **The manager hook.** One hook URL and one key for the manager agent of the board.
  - Why: the manager agent must act when a worker asks a question or a check fails in a way that a script cannot judge.
  - Verify: the [smoke test](#9-verify-the-board-end-to-end) makes it fire once for each event kind below, and the bot's run log shows each one.
  - If missing: questions wait in Needs Input with nobody to answer them. After a timeout the swarm escalates to the coordinator, so the human gets the alert instead.

  The events that the manager hook carries:

  | Event | When | Body |
  |---|---|---|
  | `needs-input` | A worker asked a question that only a person can answer | the repository, the pull request, the question, and the time |
  | `exception` | A check failed in a way that needs judgment: a merge refused for a reason that is not a wait (see the outcome table of [the merge pass](#6-scripts-the-manager-relies-on)), a `hold_merge` repository, or a launch or cleanup step that failed | the repository, the pull request, the head, and the reasons |
  | blocker lifted | Every blocker of a `blocked` item closed, so the item can get its final check and merge | the repository and the number |

  Events that do **not** go to the manager hook: `done` reports and Ready entries. A plain script handles those: the merge pass in [Scripts](#6-scripts-the-manager-relies-on). It uses no AI tokens. A Ready card that the merge pass cannot merge becomes an `exception`.

  Note for the original team: the move of `done` and Ready events to a plain merge pass is [tangentswarm #414](https://github.com/tangentcode/tangentswarm/issues/414). Until it lands, the MethBot hook also gets `done`, `pull`, and the Ready wake, and the platform Ready column waits for minbot.

- [ ] **The coordinator hook.** One hook URL and one key for the coordinator bot.
  - Why: some alerts are about the swarm itself, not about one board: an incident, a question that no manager agent answered in time, a stalled fast-track ticket, or a deploy of the swarm tools that is due.
  - Verify: a test alert reaches the coordinator's run log once.
  - If missing: those alerts are lost, or they go to a manager agent that cannot act on them.

- [ ] **How the config points at the hooks.** The swarm reads each hook from two files: one for the URL and one for the key or the signing secret. It reads them at call time and never prints them.

  Example from the original team. All files are in `~/.config/tangentswarm/`:

  | Files | Bot | How the swarm finds them |
  |---|---|---|
  | `methbot-alert-url`, `methbot-alert-key` | MethBot, manager of Project 6 | The default for a `swarm` board with no `owner_bot` (`SWARM_ALERT_URL_FILE`, `SWARM_ALERT_KEY_FILE`). The key goes as a bearer key |
  | `swarmbot-wake-url`, `swarmbot-wake-key` | swarmbot, the coordinator | The fixed default of the webhook receiver (`SWARM_WAKE_URL_FILE`, `SWARM_WAKE_KEY_FILE`) |
  | `implish-ready-wake.url`, `implish-ready-wake.secret` | ImplishBot, manager of Project 5 | An `owner_bot` entry in the Project 5 `[[boards]]` entry, with `url_file` and `key_file` |

- [ ] **Each hook fires once per event.** The swarm keeps a once-key for each event (for example the board, the repository, the pull request, and the head), keeps a failed POST, and tries it again later.
  - Why: a hook that fires twice costs twice the tokens, and two bot turns can act on the same card at the same time. A hook that is lost leaves the card with nobody to act.
  - Verify: send the same event two times. The events log shows one POST. Make the hook URL fail once. The retry sends it once.
  - If missing: the manager bot merges the same pull request two times, or never sees it.

## 5. Other routines

These are scheduled or event routines of the manager bot or the coordinator, beside the hooks of the swarm.

- [ ] **A CI failure on main.** A routine that fires on the first failed CI run on the main branch of each repository on the board.
  - Why: zero tolerance. A red main blocks every pull request behind it, and two failures are harder to separate than one. Flag the first failure, not the third.
  - Verify: run a workflow on a scratch branch that the routine also watches, and make it fail. The routine reports it once. A later success of the same workflow clears it.
  - If missing: main stays red for hours, and each new pull request fails for a reason that is not its own.

- [ ] **A periodic flow watch.** A routine that looks at the board on a schedule and reports a card that is stuck. Its prompt says: when nothing changed since the last run, say nothing.
  - Why: an event can be lost. The watch is the backup. But a report that says "no change" costs tokens and attention for nothing. See [Keep messages few](principles.md).
  - Verify: run it two times with no change between the runs. The second run sends no message.
  - If missing: a card with a lost event waits with no end. Or, with a prompt that does not say "stay quiet", the human gets a message on each run.

- [ ] **A weekly review (optional).** A routine that once a week summarizes what merged, what is stuck, and which incidents came in.
  - Why: it shows trends that one event does not show, for example the same incident class three times.
  - Verify: it runs once a week and names its sources.
  - If missing: nothing breaks, but repeated problems are seen later.

## 6. Scripts the manager relies on

A script does each mechanical step. A script is fast, repeatable, and costs no AI tokens.

- [ ] **Card moves.** A command that moves one card to one column, matched by option id, and waits out a rate limit.
  - Why: the manager agent moves cards in Triage and sends work back. A move that fails on a rate limit and is not tried again leaves the card in a wrong column.
  - Verify: move a test card with it. Exit 0 means moved or already there. A rate-limit error is tried again, and a card that a person moved during the wait is not moved back.
  - If missing: the bot moves cards with raw API calls and fails when the quota is low.

  Example: `swarm-card-move OWNER/REPO N Column --project 6` in the swarm tools. It replaced the stopgap `~/bin/p6-card-move`.

- [ ] **The merge pass.** A plain script that merges the pull requests in Ready, one at a time, with no AI. It replaces the final check of the manager agent, so it must keep every condition of that check. See [Human Review and Ready](review.md#human-review-and-ready) and [Stacked pull requests](workflow.md#stacked-pull-requests). A condition that needs judgment is not dropped: it becomes an `exception` for the manager agent. For each pull request it checks the exact head:
  1. The current head is the head that passed the Staging step. On a board with no staging site, it is the head that passed the automated pass into Ready. For a `human-review` pull request, it is also the head that was in Human Review when the human moved the card to Ready. A clean review and green CI on a newer head are not enough: that head never passed staging and the human did not approve it. If the head changed, the card goes back to In Progress, not to Done.
  2. The automated review is clean on that head, and no review thread is open.
  3. The required CI passed on that head. A skipped or canceled run does not count.
  4. The pull request merges cleanly with the current main.
  5. The body names the issues it closes.
  6. It does not have the `blocked` label.
  7. Its repository is not in `hold_merge`.
  8. It is not stacked on unmerged work. A stacked pull request names its base in a banner, and its head contains the commits of the base. If the banner names an open base, or the head contains the commits of another open pull request in Human Review or Ready, it waits in Ready until the base merged to main.
  9. A check of the final review that a script cannot do, such as the `## Variants` rows of a parser, tree, or media change, goes to the manager agent as an `exception` before the merge.

  When every check passes, it merges with a merge commit pinned to that head, moves the cards to Done, and rechecks the other Ready pull requests against the new main. Each failed check has one outcome, and the reason goes in the log and on the card:

  | Outcome | Checks | Hook |
  |---|---|---|
  | Wait in Ready | Required CI still runs (3), the `blocked` label (6), an open stacked base (8) | None. The pass tries again later. A lifted `blocked` hold sends the blocker-lifted wake |
  | Back to In Progress | A changed head (1), a conflict with main (4) | None. The coordinator relays the reason to the worker |
  | `exception` | A review that is not clean or an open thread (2), failed CI (3), no closing link (5), a `hold_merge` repository (7), a judgment check (9) | The manager hook, once per pull request and head |
  - Why: a merge after a clean review is mechanical. An AI turn for each merge costs tokens and is slower. The manager agent gets only the failures that need judgment.
  - Verify: the [smoke test](#9-verify-the-board-end-to-end) merges the test pull request with no manager hook call. For the stacked check, put a test base pull request in Human Review and a pull request stacked on it in Ready. The merge pass must not merge the stacked one. After the base merges, it may. For the head check, push a new commit to a test pull request in Ready, and let its review and CI pass. The merge pass must not merge it, and the card goes to In Progress.
  - If missing: each merge costs a bot turn, and merges stop when the bot is out of tokens. A merge pass with no stacked check merges the changes of a base that the human did not approve yet, because the stacked head contains them and merges cleanly with main. A merge pass that checks only the reviewed head merges a head that never passed staging, and that the human never saw. In the original team, platform merges stopped while this script was not yet in place. See [tangentswarm #414](https://github.com/tangentcode/tangentswarm/issues/414).

- [ ] **Deploy on merge.** A plain script that the merge trigger runs. It deploys the merged commit of a project that deploys itself when main changes, for example the swarm tools.
  - Why: a merged fix that is not deployed does not fix anything. A script on the host costs no CI minutes and no AI tokens.
  - Verify: merge a test change. The script logs the deployed commit, and the service reports that commit.
  - If missing: main and the running service drift apart, and the next incident is checked against the wrong code.

  Example: `~/bin/swarm-flow-live-deploy SHA` puts the swarm daemon on the merged commit under the shared lock and restarts only that service.

- [ ] **The host deploy unit of each repository.** For a repository with a `[deploy_on_merge]` entry, a systemd unit on the coordinator host that deploys the head of the branch. See [The host unit contract](tooling.md#the-host-unit-contract).
  - Why: the swarm only starts the unit. It can start it twice for one head, from the webhook and from the reconcile pass. So the unit must be idempotent: it compares its `.deploy-sha` with `origin/<branch>`, and it does nothing when they are the same. Otherwise it builds, swaps an atomic symlink, and writes the new `.deploy-sha`.
  - Verify: start the unit two times with no new commit. The second run changes nothing. Make the build fail on a test branch. The unit exits with a status other than 0, and the site still serves the old sha.
  - If missing: a second start rebuilds for nothing or serves a half-built site. A failed deploy that exits 0 is recorded as a success, and nothing tries again.

- [ ] **Park and resume.** Commands that park an idle worker session and resume it in its own window and worktree.
  - Why: a parked session uses no memory and no tokens, but keeps its context. The manager agent or the swarm resumes it when the card comes back to In Progress. See [Park a worker session](workflow.md#park-a-worker-session).
  - Verify: park a test worker, then resume it with a message. It continues with its old context.
  - If missing: idle workers fill the cap, or a worker loses its context and starts over.

  Example: `swarm-park`, `swarm-resume`, and `swarm-wake TARGET [MESSAGE_FILE]`. `swarm-wake` resumes a parked worker first and then sends the message.

## 7. Rules for the manager bot's prompt or memory

Put these rules in the manager bot's standing prompt or its memory. A rule that is only in a chat is lost at the next session.

- [ ] **Triage approval.** Approve each sensible Triage issue that does not have the `human-review` label into Backlog. Never move a `human-review` issue out of Triage. Ask the human only for real input: product direction, money, or a security trade-off. See [Triage](workflow.md#triage).
- [ ] **Dedupe.** Before approval, search for an open issue that asks for the same thing. Merge the two into one issue, and close the other as a duplicate with a link.
- [ ] **Incidents.** Each incident report is closed against a cause ticket: a ticket that fixes the class of failure, not the one case. Link the cause ticket in the close comment. See [Incident reports](workflow.md#incident-reports).
- [ ] **Park idle workers.** A worker whose card left In Progress, with its work pushed, is parked, not left open. See [Park a worker session](workflow.md#park-a-worker-session).
- [ ] **Deploys are local swarm deploys.** A repository that deploys when main changes deploys through its `[deploy_on_merge]` unit. Never add a GitHub Actions deploy workflow, and never deploy by hand after a merge. If a merge did not deploy, read `swarm-repo-deploy log` before you act. See [Swarm-triggered local deploys](tooling.md#swarm-triggered-local-deploys).
- [ ] **Report merges.** After a merge, report it once, in one line, where the human reads: the pull request, what it changed, and the deploy state if there is one. Do not send acknowledgements. See [working-agreements.md](working-agreements.md).

For each rule:

- Why: the manager bot starts each turn with only its prompt, its memory, and the event. A rule that it does not have, it does not follow.
- Verify: give the bot a test event for the rule (a duplicate issue, a test incident) and check what it does.
- If missing: the bot asks the human questions that it can answer itself, keeps duplicates, or closes an incident with no fix for its cause.

## 8. Token budget

- [ ] **Scripts do the mechanical steps. AI wakes only for judgment.**
  - Why: each hook call starts an AI turn. A turn costs tokens even when it only confirms that a check passed. A board with many cards can wake its bot hundreds of times each day. A script does the same check for no tokens, gives the same answer each time, and runs at once. The tokens that remain go to the work that needs a model: triage, briefs, questions, and failures that a script cannot judge. Also, a bot that is woken for everything learns to skim its events, and then misses the one event that needs it.
  - Verify: count the hook calls of one day, by event kind, in the events log. Each kind must be one that needs judgment. A `done` or a Ready entry must not be in the list after the merge pass is in place.
  - If missing: the bot runs out of tokens in the middle of the week, and the board stops.

  Examples of the split:

  | A script does it | The manager agent does it |
  |---|---|
  | Move a card, merge a clean pull request, deploy on merge | Triage, dedupe, write a brief |
  | Retry on a rate limit, keep and retry a lost POST | Answer a worker's question, or pass it to the human |
  | Park and resume a worker, start the next Backlog ticket | Judge a failed check that is not a wait |
  | Find a stuck card and say nothing when nothing changed | Close an incident against its cause ticket |

## 9. Verify the board end to end

Do this smoke test on each new board, and again after each change to the hooks. Use a scratch repository on the board, or a test ticket that changes only a test file. Do not use a real feature.

- [ ] **A test ticket goes from Triage to Done.**
  1. Open an issue with a trivial change, for example "Smoke test: add a line to a test file". It arrives in Triage.
  2. The manager agent approves it into Backlog.
  3. The fill starts a worker. A draft pull request with a closing link opens, and its card is in In Progress. The issue card is in Active.
  4. The worker hands off. The card goes to Auto Review, and the automated reviewer reviews the head.
  5. The review is clean. On a board with a staging site, the card passes Staging. The card goes to Ready.
  6. The merge pass merges the pull request. The pull request card and the issue card go to Done, and the issue closes.
  7. The worker session is parked or closed, and its worktree is removed.
- [ ] **Each hook fires once.**
  - Make the test worker ask one question with its needs-input tool. The manager hook fires once with `needs-input`. Answer it on the pull request. The worker resumes once.
  - Make one exception check fail on purpose: remove the closing link from the body of a test pull request before it enters Ready. The manager hook fires once with `exception`, and there is no merge. Put the link back.
  - Make one wait check fail: add the `blocked` label to a test pull request in Ready, with a comment that names a test blocker. The merge pass does not merge it, and the manager hook does not fire. Close the blocker. The manager hook fires once with the blocker-lifted wake, and the merge pass merges it.
  - Make a CI run fail on a watched scratch branch. The CI routine fires once.
  - Push a new commit to a test pull request while it is in Ready. The merge pass does not merge it, and the card goes to In Progress.
  - Put a second test pull request, stacked on the first, in Ready while the first is still in Human Review. The merge pass does not merge it, and no hook fires for the wait. Approve the first, and the merge pass merges both in order.
  - Look at the events log. Each hook shows exactly one call for each event above, and no call for the `done` report or the Ready entry.
  - Why: each hook has a separate URL, key, and trigger. One working hook does not prove the others.
  - If missing: the first real question or failure finds the broken hook, and a person waits for an answer that never comes.

Write the result of the smoke test on the setup ticket of the board: the test issue, the test pull request, and the events log lines for each hook.
