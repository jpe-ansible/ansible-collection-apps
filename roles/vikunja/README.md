# vikunja

Installs and configures [Vikunja](https://vikunja.io), a self-hosted task
manager.

## Installation

Included via the `Configure Vikunja task management` play in
`playbooks/site.yml`. Converge just this role:

```sh
ansible-playbook playbooks/site.yml --tags vikunja --diff
```

## Usage

Role defaults live under `defaults/main/`; override them in inventory group
variables. The rendered configuration comes from `templates/config.yml.j2`.

Narrow a run with `--skip-tags` on `vikunja_operator_access`,
`vikunja_agent_access`, `vikunja_mcp_read_access` or
`vikunja_openhands_trigger`, and limit the token
loop to named identities with
`-e '{"vikunja_mcp_token_only_users": ["svc-mcp-clerk"]}'` (empty means all).

## Agent roles

The per-caller roles are `workstation`, `hermes`, `pepper`, `untrusted`,
`machines`, `jobs`, `inbox`, `acceptance`, `triage`, `nightly`, `windows`,
`openhands` and `loop`. `vikunja_agent_roles_enabled` is the on/off list and
defaults to empty. The `vikunja_agent_project_sets` map names `domain`, `work`, `inbox`,
`windows`, `jobs`, `hermes_board`, `donna_board`, `acceptance` and `openhands`;
each list defaults to empty, except `openhands`, which is
`[openhands_vikunja_task_project_id]` when that shared value is set and empty
when it is 0. The role merges the JSON object in `VIKUNJA_AGENT_PROJECT_SETS`
over those lists, rejects unknown set names, and gives each enabled role bot
exactly the direct project shares and rights in its `project_permissions` map.

Every caller that the shared registry gives app logins (`agent_callers_app_logins`
from `dryvist.homelab.agent_callers`, rows with `app: vikunja` and
`caller: true`) is an active role too, with no row, switch or variable in this
repository: the play loads the registry, and `vikunja_agent_caller_scope`
gives each such caller the workstation's project reach, with the Hermes board
read-only, and the workstation token with every delete action dropped. Its bot user is `svc-agent-<caller>`,
and its store leaves and field names come from its registry row. A login
password is read from `vikunja_agent_passwords` by the row's `password_field`,
so a new agent needs no password variable of its own.

## Agent boards

A caller of the Hermes class reaches its own board and the board of the scheduled checks.
Its own board is the project set `<role>_board` and the checks' board is the set `acceptance`,
so the exact role shares grant both and remove every other share. Only the role `acceptance`
may delete tasks, and it reaches the checks' board alone.
A role in the list above has a board when its `project_permissions` name that set.

When `vikunja_agent_boards_enabled` is on, the role resolves each board. A project id in
the set is used as it is. Without one, the role looks for the title among the top-level
projects of `vikunja_agent_boards_owner_username` (`example-agent` matches "Example Agent")
and creates the project when there is none. It never renames, moves or deletes a project,
and it stops when a board is not clear. A board without a kanban view gets one.

## Declared projects

`vikunja_declared_projects` lists projects that the role keeps for
`vikunja_declared_projects_owner_username`. It is empty by default.

```yaml
vikunja_declared_projects:
  - title: Platform
    id: 12
  - title: Backups
    parent_project_id: 12
```

An entry with `id` renames that project and leaves it where it is. An entry
without `id` creates the project under `parent_project_id` (default 0, the top
level) when the owner has none of that title there. The role never deletes,
moves or archives a project. The ids land in `vikunja_declared_project_ids`,
and the tag is `vikunja_declared_projects`.

A new project changes the subtree of its parent, so add its id to every project
allowlist that holds the parent.

## OpenHands trigger

The role provisions the `openhands` bot for the hand-created trigger project:
it creates the service user, shares the project with it, pre-creates the
`openhands:running`, `openhands:done` and `openhands:failed` status labels as
that user, and mints an `openhands-trigger` API token scoped to reading
tasks, commenting on them, and applying or removing the bot's own labels. The
token is published to OpenBao at `secret/apps/openhands-vikunja`, field
`token`.

The trigger project and the `openhands` trigger label are created by hand,
never by this role; the share is made as the automation account that owns the
project. The project is matched by
`vikunja_openhands_project_id` (set it to empty to skip the share), the
labels by title.

## Read-only tracker account

The role shares every project the read-write automation account owns with the
read-only tracker service account at Read permission. The project list is
derived at converge time from the owner's own project pages, never pinned by
id, so a project moved between parents keeps its explicit grant where an
inherited one would vanish. The share is additive: the owning account keeps
ownership, and no share is ever revoked. The share runs independently of the
operator block, so the tracker keeps its reads even when the human operator
account is not provisioned.

## Tracker conventions

Agents and people follow one set of tracker conventions, and the role keeps
the tracker matching it on every run. Two lists live in
`defaults/main/17-tracker-conventions.yml`: `vikunja_tracker_labels` declares
the labels `epic`, `needs:split`, `needs:info`, `from:untrusted`,
`operator:step`, `openhands:ready`, `gpu:yes`, `gpu:no`, `size:1`,
`size:2`, `size:3`, `size:5`, `size:8`, `size:13`, `Won't`, `check:stale`,
`check:duplicate`, `coding:no`, `asked`, `dev-job:proposed`, `approved`,
`dev-job`, `dev-job:planned`, `dev-job:validated`, `dev-job:blocked` and
`review`, each with a colour and a
description, and `vikunja_tracker_buckets` declares the kanban buckets
`Backlog`, `Ready`, `In progress`, `Blocked` and `Done` — only `Ready` carries
a work-in-progress limit (10; 0 means no limit). The declared default bucket is `Backlog` and the
declared done bucket is `Done`.

An account sees a label only when it created the label or can read a task that
carries it. The role therefore keeps one finished task, `Label catalog (keep)`,
in the first board project the label owner can write, with every declared label
on it.

`vikunja_tracker_bucket_renames` maps old titles to declared ones for a board
that still uses them (`To-Do` to `Backlog`, `Doing` to `In progress`): a
bucket still carrying its old title is renamed while the new title does not
exist yet on that view, and never recreated. `vikunja_tracker_board_projects`
lists the project ids the board reconcile runs on — derived from the app-agent
domain project set when one is declared, and empty by default, which leaves
the buckets untouched.

The reconciles create missing labels and buckets, align the declared buckets'
limits and positions so the declared five come first in the declared order,
and point each project's kanban view at the declared default and done buckets
(it fails loudly on a project without a kanban view rather than creating one).
They never delete a label or a bucket: an existing label is left exactly as it
is, and a bucket outside the declarations keeps its place after the declared
five and is never renamed, emptied or deleted.

## Outgoing requests

Webhooks may target private network addresses. This rests on two assumptions:
webhooks are created only through this repository's automation, and every
Vikunja user is the operator or an agent bot. If either assumption changes,
turn `vikunja_outgoing_requests_allow_non_routable_ips` off or route webhooks
through a proxy (`outgoingrequests.proxyurl`).

`vikunja_task_webhooks` declares those webhooks, one row per project, created
as the project's automation owner when absent and never deleted. Each is
signed with the row's own `secret` when it has one, otherwise with the
route-only secret `vikunja_task_webhook_secret` (default: env
`VIKUNJA_TASK_WEBHOOK_SECRET`); the run fails if a row has neither, or if a
live webhook's events differ from its row.

Set `vikunja_task_events_enabled: true` to create or update one Basic-auth
webhook on every project visible to `vikunja_task_events_owner`. The default
owner is the first entry in `vikunja_mcp_ro_share_owner_usernames`. The target
URL uses the Cribl Stream worker and published task-event source port by default; set
`vikunja_task_events_url` only to override it. Set
`VIKUNJA_TASK_EVENTS_PASSWORD` in the converge environment for both Vikunja and
Cribl. The default Basic user is `vikunja-task-events`; override
`vikunja_task_events_basic_user` only when both roles use the same value. Enable
`cribl_stream_vikunja_task_events_enabled` on the Cribl role to accept the
computed Basic header.
