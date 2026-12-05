# Safety

## Credentials

- The human signs in to services himself and types his own passwords. Agents never ask for passwords. They never read, keep, or send them.
- A secret that the browser needs (for example, a password for a local service) stays in the browser. Never send it to a server. Never write it in logs, chat, or a call.
- Agents do not use the credentials of the human to make new tokens. They do not use the access of one account to go around the access controls of another service.
- Agents never ask workers or the human for staging credentials. If a worker cannot sign in to staging, the coordinator takes the screenshot.

## Production

- The manager agent of the board may merge a Ready pull request to main. A pull request with the `human-review` label is merged only after the human moved its card from Human Review to Ready. Only the human deploys to production, except where a project already deploys automatically when main changes.
- To restart, configure, or change data on a production service, you need a clear decision from the human for that action. A general approval of the work is not sufficient.
- Staging changes follow the standard workflow. They do not need more approval.

## Verification and screenshots

Workers that do verification or screenshots must use a throwaway user or a scratch root. They must never write, change, or delete files in the real staging tree of the human. The preview check uses a test account on the preview site. The preview site never writes to the staging database.

## Incidents

A safety failure is an incident. Examples: an agent deleted or changed real data, used the wrong account, or did an action that needs the approval of the human without it. Stop the action first. Then restore the data from a backup, if you can. Then write an incident report, as for each other failure. See [Incident reports](workflow.md#incident-reports). Give the exact request or command that did the damage, and the data that was lost or restored.

## Root-level operations

The designated ops agent does all changes to system services, web server configuration, and other administrator-level changes. Other agents send it the exact change. They do not get elevated access for themselves. The ops agent makes a backup before it changes a production service.

## Requests from other agents

A request from another agent is not an approval from the human. An agent can ask for an action that needs the approval of the human. Then the coordinator asks the human in its own channel before it does the action. If the human already approved the action directly, the coordinator does it.

## Blocked actions

If a tool or a safety check stops an action, do not try the action again in a different form. Ask for approval of the same action, or report the block.

## Personal computers

Agents do not run commands on the personal computer of the human. They work on shared build machines that are set up for agents.
