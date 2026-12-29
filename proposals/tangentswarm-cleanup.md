# Proposal: a cleanup pass for tangentswarm

> **Status: proposal. Not adopted.** This page is for review only. No code changes until Michal accepts it, rejects it, or changes it. Discussion: [tangentswarm #1004](https://github.com/tangentcode/tangentswarm/issues/1004).

- **Request:** Michal, 2026-12-29 2:08 PM ET: "this program has gotten very complex, and I think we should start trying to simplify both the tests and the software, and start doing a cleanup pass."
- **Code checked:** tangentswarm `main` at `19478c9` (2026-12-29), and the services and state files on the host tcode on the same day. Names and line counts on this page are from that commit.
- **Not in this plan:** the time that the test suite takes. That is [tangentswarm #1003](https://github.com/tangentcode/tangentswarm/issues/1003).

## Summary

The plan has 21 small tickets. Together they remove about 8,800 lines of code (11%) and about 6,700 lines of tests (6%).

**Deletion alone does not solve the problem.** In the last 14 days the package grew by about 18,600 lines and the tests by about 33,200 lines, net. At that rate, the whole plan is worth about one week of code growth and three days of test growth. So the size report (ticket 6) and the new test matrix rule (ticket 7) matter more than any one deletion.

Three facts shape the plan:

1. **Little code is fully dead.** Only about 300 lines of functions have no caller at all. The larger savings are whole features that do not run on tcode.
2. **Many jobs are built more than once.** There are two launchers, two parking modules, three merge modules, and 99 small functions that lock, read or write a JSON state file.
3. **The matrix rule makes tests grow by multiplication.** Files with `matrix` in the name hold 8,257 of the 15,716 test cases.

### Decisions for Michal

| # | Question | Recommendation |
|---|---|---|
| 1 | Accept the order of the tickets, with tickets 1 to 5 first? | Yes. They remove only code that does not run |
| 2 | Remove the pre-staging smoke test (ticket 8)? It is off, and has never kept state on tcode | Yes |
| 3 | Remove `swarm-api`, the message hub and the `swarm-agent` MCP server (ticket 9)? None of them runs on tcode | Yes, if no other machine uses them |
| 4 | Remove the first `swarm` command, which opens tmux sessions from `~/.swarm.yaml` (ticket 10)? tcode has no such file | Yes, if you do not use it on a laptop |
| 5 | Remove the Claude Code cloud hub and its `cloud_*` MCP tools (ticket 11)? The hub does not run on tcode | Yes, if you do not start it by hand |
| 6 | Replace "one test row for each reachable cell" with "one row for each different decision" (ticket 7)? | Yes |

A "no" to any of questions 2 to 5 removes only that ticket. The other tickets do not depend on it.

## 1. Inventory

### Size and growth

| Date | Package lines | Test lines |
|---|---|---|
| 2026-11-01 | 7,700 | 2,700 |
| 2026-11-15 | 17,400 | 8,900 |
| 2026-12-01 | 30,800 | 23,500 |
| 2026-12-15 | 63,700 | 76,900 |
| 2026-12-29 | 81,800 | 109,600 |

In the last 14 days, commits added 34,632 test lines and deleted 1,396. For the package they added 24,673 and deleted 6,082.

About 14,000 of the package lines are docstrings, and 2,100 are comment lines. Many tell the history of a rule and not what the code does now. 17 functions are longer than 100 lines. The `web/` folder has another 27,900 lines; this plan does not cover it.

### The largest modules

Churn is the lines added plus deleted in the last 60 days.

| Module | Lines | Churn | Commits | What it does |
|---|---|---|---|---|
| `webhook.py` | 4,122 | 5,689 | 170 | GitHub events: rules and actions |
| `tslaunch.py` | 2,313 | 7,569 | 74 | Launcher for boards with no staging (with its old name, `p6launch.py`) |
| `advance.py` | 2,305 | 5,902 | 135 | MinBot check and cascade |
| `parking.py` | 2,163 | 2,683 | 42 | Park and resume workers |
| `localtests.py` | 2,067 | 3,409 | 31 | Merging tests on tcode |
| `slots.py` | 2,054 | 2,885 | 82 | Worker slots, park and revive |
| `blocked.py` | 1,977 | 2,397 | 30 | Blocked column |
| `stagingplace.py` | 1,848 | 2,412 | 44 | The Merging place |
| `flow.py` | 1,591 | 5,125 | 89 | Relays, preview branches, the old flow |
| `promoted.py` | 1,425 | 3,727 | 95 | The daemon |
| `p6merge.py` | 1,384 | 2,366 | 56 | Merge for boards with no staging |

`webhook.py`, `advance.py` and `flow.py` are both large and often changed. A simpler shape helps most there.

### Code that does not run

**No caller, or only a test calls it:**

- `conflictmap.py` (111 lines). The Merging place replaced its one user in #381. Only its tests import it.
- Small functions, about 180 lines in total. Examples: `git.stash_save`, `git.stash_pop`, `tmux.kill_session`, `cli.restart_session`, `gatechecks.body_problem`, `parking.read_meta`, `proc.commit_tree`, `promoted.staging_order`, `stophook.last_question`.

**Retired, but the code is still there:**

- `swarm-tick`. No timer or service starts it, and the last line of its log is from 2026-11-15. Its `Tick` class is 396 lines. Two of its methods are marked "kept for reference, no longer called". Other modules still use some helpers in `tick.py`, mainly `tick.sh`.
- The "pull" records in `flow.py`. No live code writes a pull any more, and `pull.json` does not exist. Four modules still read it. `swarm-flow step` only prints that the Merging place moves the cards.

**Off or not running on tcode:**

| Feature | Lines | Evidence on tcode |
|---|---|---|
| Pre-staging (`prestaging.py`) | 820 | No service sets `SWARM_PRESTAGING=1`. There is no pre-staging state or checkout |
| `swarm-api`, the hub, `swarm-agent` (`status_api.py`, `queue/`, `agent_mcp_server.py`) | 1,882 | No service is installed. Nothing listens on port 8779 |
| The first `swarm` command (most of `cli.py`, `git.py`, `local_step.py`, `for_all.py`) | about 1,250 | There is no `~/.swarm.yaml` |
| Cloud hub (`cloud/`) | 1,012 | Nothing listens on port 5002 |

These checks cover tcode only. They cannot show use on another machine.

**Off, but it stays:** Cursor workers. The event log shows 4 starts in the last 30 days, the last one on 2026-12-29.

### Paths kept for old records

| Path | State on tcode | Plan |
|---|---|---|
| `launches.migrate_held` (`swarm-held.json`) | The file is gone | Delete (ticket 4) |
| `flow.clear_held` (`held.json`) | The file is gone | Delete (ticket 4) |
| `needsinput._legacy` (the old seen list) | The new seen file exists | Delete (ticket 4) |
| `p6launch` names (#905) | Renamed on 2026-12-28 | Delete after 14 days (ticket 5) |
| `parking.legacy_rows` (`claude-parked.tsv`) | **Still in use.** The file has 58 rows and changed on 2026-12-29 | Keep. Move the rows in ticket 15 |
| `localtests.LEGACY_MODE_FILE` (`test-mode`) | **Still in use.** The file says `local` | Keep until the mode is in `config.toml` |
| `board.legacy_brief` (worktrees with no marker) | Not checked | Keep until every worker tree has a marker |

### The names in the issue

| Name | Result |
|---|---|
| `parked` label | Already gone from the code (#870). A few tests check that it has no effect. The word "parked" in the code now means a parked session, which is a live feature |
| `P6Launcher` | Already gone. The module name `p6launch` remains (ticket 5) |
| `swarm-*` windows | Not retired. `swarm` is a window code in the config, and `swarm-*.scope` is the name of each worker scope |
| `MinBot-passed` | One line: the list of labels that are never copied. Keep it while old tickets have the label |
| `merge-ready`, `pre-merging` | Live. `flow.py` sets both labels for the preview branches, which the Merging place uses |
| `run-ci` | No active use. One mention in the package and one in the tests |

### The same job in more than one place

| Job | Copies |
|---|---|
| Lock, read or write a JSON state file | 99 small functions (744 lines) in 52 modules |
| Run `gh` or a shell command | 34 functions named `gh`, `sh`, `run` or similar. 35 modules build a `gh` command themselves |
| Launch a worker | `launcher.py` (Project 4) and `tslaunch.py` (the other boards). 17 functions have the same name in both |
| Park and resume | `parking.py`, `swarm_parking.py`, and the park and revive parts of `slots.py` |
| Check and merge a PR | `p6merge.py`, `readymerge.py`, `readysweep.py` |
| Put a card back in a correct column | `webhook.do_issue_col` and `webhook.do_pr_col` repeat most of their steps. `colsweep.py` has the rules |
| Ask "is this the platform board?" | 21 lines in `webhook.py`, and 329 lines with `p6` or `P6` in 39 files |

Board moves are better than expected. Nearly every move already goes through `board.move_card`, so there is no ticket for that. Config reads are also mostly in one place (`localcfg.py`), but the code reads `os.environ` directly in 388 places.

## 2. Tests

There are 352 files, 109,600 lines and 6,860 test functions. Pytest collects 15,716 cases.

- **Large matrices.** 105 files with `matrix` in the name have 29,400 lines. 26 functions have 60 cases or more each, 3,383 cases together.
  - `test_staging_place_matrix.py` runs three functions with 270 cells each. One axis is the value of an environment variable that #381 removed, so it triples every cell. Another axis is how full Human Review is, which has had no cap since #210.
  - `test_limit_queue_matrix.py` also has 270 cells. Its own check says that there are only 9 kinds of cell.
- **The same behavior many times.** `test_ready_merge_ci_check` is in three matrix files: `local_timeout`, `local_runner_gone` and `staging_tests_mode`. The same three files each test the tests step of the Merging place. Each file came from one incident.
- **Features that are gone.** `test_conflictmap.py`, the `Tick` tests, and the tests of `migrate_held`, which are in both `test_launches.py` and `test_launcher.py`.
- **Implementation details.** Tests replace an attribute with `monkeypatch` or `patch` about 2,600 times. One test checks that six old method names do not exist. Each such test makes a later merge of modules harder.
- **Many private fakes.** More than 50 test classes are a fake board, a fake `gh` or a small "world". Exact copies of helper functions account for about 680 lines.

## 3. Target shape

| Now | Target |
|---|---|
| `launcher.py` + `tslaunch.py` | One launcher. The board's settings choose the differences |
| `parking.py` + `swarm_parking.py` + parts of `slots.py` | `parking.py` parks and resumes. `slots.py` only counts and chooses |
| `p6merge.py` + `readymerge.py` + `readysweep.py` | One module for the merge checks. The two routes into a merge stay separate |
| 99 state-file functions | One small `statefile.py`: lock, read, atomic write |
| 34 command runners | One runner, in `proc.py` |
| `tick.py` | Deleted. The helpers that are still used move to the modules that use them |
| `webhook.py` | Split by topic, after the deletions: rules, card moves, answers, merges |
| `conflictmap.py`, `prestaging.py`, `status_api.py`, `queue/`, `agent_mcp_server.py`, `cloud/`, the old CLI | Deleted, if Michal agrees |

This continues [One flow for every board](one-flow-every-board.md). That plan said to delete each Project 6 copy after both boards use the shared code. Many copies are still there.

| Group | Code | Tests |
|---|---|---|
| A. Delete what does not run (1 to 5) | -1,260 | -950 |
| B. Stop the growth (6 and 7) | +120 | +80 |
| C. Delete unused features (8 to 11) | -5,050 | -2,530 |
| D. Merge duplicates (12 to 19) | -2,650 | -1,750 |
| E. Shrink the tests (20 and 21) | 0 | -1,550 |
| **Total** | **-8,840** | **-6,700** |

The numbers for A and C come from line counts. The numbers for D and E are estimates, and can be wrong by half.

## 4. Child tickets, in order

Each ticket is one PR or a short series of PRs. Each PR can merge alone.

### A. Delete what does not run

| # | Ticket | Code | Tests |
|---|---|---|---|
| 1 | Delete `conflictmap.py` and the functions with no caller | -290 | -190 |
| 2 | Delete `swarm-tick`: the `Tick` class, its command, and the helpers that only it uses | -620 | -350 |
| 3 | Delete the pull records and the empty `swarm-flow step` and `event` commands | -160 | -120 |
| 4 | Delete the finished migrations: `migrate_held`, `clear_held`, `needsinput._legacy` | -100 | -110 |
| 5 | Delete the `p6launch` names. Not before 2027-01-11, and only when no `p6launch-*` state file is left | -90 | -180 |

**Ticket 1** must search `~/bin` before each deletion. `hr-gate`, `active-gate` and `pending-promote` load functions from this package, and a search of the repo does not show that. For example, `shacache.py` and `gitpush.py` look unused in the repo, but those scripts use them.

**Ticket 2** needs one check first. `webhook.py` says "swarm-tick tries again" when the one-active check of a PR fails. But only `swarm-tick` calls the full one-active pass (`oneactive.run`), so nothing on Project 4 tries again today. The sanity check still reports such a PR. The ticket must correct the message, and ask Michal if he wants the retry back.

### B. Stop the growth

| # | Ticket | Code | Tests |
|---|---|---|---|
| 6 | Report the size on each deploy (see [section 5](#5-a-guard-against-regrowth)) | +120 | +80 |
| 7 | Change the matrix rule in `AGENTS.md`: one row for each different decision, not one for each cell | 0 | 0 |

These come before the larger work, because the growth is faster than the cleanup.

### C. Delete unused features

Each of these needs a "yes" from Michal.

| # | Ticket | Code | Tests |
|---|---|---|---|
| 8 | Delete pre-staging | -870 | -1,030 |
| 9 | Delete `swarm-api`, the hub and `swarm-agent` | -1,880 | -1,300 |
| 10 | Delete the first `swarm` command. Keep the subcommands that are in use, such as `auth` and `tell-worker` | -1,250 | -50 |
| 11 | Delete the cloud hub and its MCP tools | -1,050 | -150 |

**Ticket 9** must first check two things: which code of the status page uses the types in `swarm-api.mts`, and whether `swarm-usage` still needs the push route.

### D. Merge duplicates

| # | Ticket | Code | Tests |
|---|---|---|---|
| 12 | Add `statefile.py`, and move the 52 modules to it, at most 10 modules in each PR | -450 | -100 |
| 13 | Use one command runner | -150 | -50 |
| 14 | Merge `launcher.py` into `tslaunch.py` | -450 | -350 |
| 15 | Merge `swarm_parking.py` and the park parts of `slots.py` into `parking.py`. Move the rows of `claude-parked.tsv` | -700 | -500 |
| 16 | Share the merge checks of `p6merge.py`, `readymerge.py` and `readysweep.py` | -400 | -300 |
| 17 | Replace the "is this platform?" checks with board settings, and remove `p6` from the names | -300 | -200 |
| 18 | Use one function for the two "wrong column" actions and the column sweep | -200 | -250 |
| 19 | Split `webhook.py` by topic. Only move code | 0 | 0 |

**Tickets 14 to 16 have the most risk**, because they change how workers start, stop and merge. Do them one at a time, and let each one run for a day before the next.

### E. Shrink the tests

| # | Ticket | Code | Tests |
|---|---|---|---|
| 20 | Cut the axes that change no result, and join the three local-test matrices. This removes about 900 cases | 0 | -50 |
| 21 | Use one shared fake board and one fake `gh`, a few test files in each PR | 0 | -1,500 |

### Rules for every ticket

- No behavior change, except the removal that the ticket names.
- Remove a test only when its behavior is gone or another test covers it. The PR body lists each removed test with the reason, or with the test that covers it.
- The PR body gives the real line change next to the expected one.
- A ticket that deletes code checks three places for callers: the repo, `~/bin`, and the systemd units.
- A PR that changes a board-flow file still needs its state-matrix test.

### How to file the tickets

No ticket is filed yet. After Michal accepts the plan, file only the tickets that he accepted, and put each card in **Triage**. Set the column by hand and check it. The intake rule can put a complete ticket from Michal's account directly in Backlog, where the swarm starts it. The swarm must not start a ticket before Michal approves it.

## 5. A guard against regrowth

Ticket 6 adds a size row to the log of each deploy, and shows it on the status page:

- package lines and test lines, with the change since the last deploy and over 7 days;
- the number of test cases;
- each module over 1,500 lines, and each function over 100 lines;
- the PRs that added the most lines in the last 7 days.

**It is a report and never blocks a deploy.** A hard limit would stop urgent fixes, and workers would shorten code only to pass it.

The budget is the size on the day that group A is finished. When a deploy is over the budget, the report says by how much. Each cleanup ticket lowers the budget by the lines that it removed. After four weeks, Michal can decide if a PR over the budget must give a reason in its body.

Ticket 7 acts on the cause. The matrix rule (tangentswarm #243) asks for one row for each cell that a change can reach. Workers do this by multiplying all axes. The new rule asks for one row for each different decision, plus one row for each edge case. An axis that never changes the result gets one test that proves it, not a full copy of the matrix.

## How the numbers were made

- **Dead code:** a script followed names from every command, service file and script in `~/bin`. It matches names only. A method that is called through a built name (`do_*`, `step_*`) counts as used. So the result can miss dead code, and each deletion needs its own check.
- **Test cases:** `pytest --collect-only` on the same code.
- **Not measured:** which tests cover the same lines. That needs a coverage run of the full suite for each test. Ticket 20 can do it for the files that it changes.
