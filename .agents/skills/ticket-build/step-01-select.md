# Step 1: Select the ticket

Produces one startable ticket: its canonical ref, GitHub issue number (if published), `find` output, checkpoints, and why it was chosen.

## Sync

Bring the planning repo up to date: `scripts/repos.sh sync`. A non-zero exit names uncommitted changes or a failed fast-forward; never reset, stash or merge to force them. {% if workflow.mode == "headless" %}HALT with the repos it names.{% else %}Show the user what it names and wait.{% endif %}

`_bmad-output` must now be on `main` and clean; otherwise HALT. Cut `docs/<initiative>-build-<date>` from it and switch, so every mirror write and the plan land off `main` (rename the branch to `docs/<initiative>-build-<ref>` once the ticket is known).

Then ask Sofia for the Tracker sync: invoke `bmad-agent-po` with an explicit request to sync ticket status from the tracker, so `next` sees GitHub's state; pass `--synced` to `next`.

## Choose

{% if workflow.ticket_ref %}
The ticket is `{{ workflow.ticket_ref }}`: resolve it with `tickets.py find {{ workflow.ticket_ref }}` (pass the epic folder first when the ref is a bare entry id); a non-zero exit HALTs with find's error. It must be in the `ready_to_start` group of `tickets.py next --synced`; otherwise HALT with its group and its `waiting_on`, `blocked_reason` or `unknown`.
{% else %}
Take the first `ready_to_start` row of `tickets.py next --synced` on the active initiative, in build order, and resolve it with `tickets.py find` on the row's `ref`. Nothing startable: HALT with `no startable ticket`, listing the blocked rows and their reasons.
{% endif %}

From here on use the canonical ref `find` returned, never a bare entry id: `bmad-build-auto` resolves it with `find` alone.

A preflight branch for the ticket (`docs/*-preflight-<ref>`, local or remote) not yet merged into `main` HALTs: the build would read the unrefined ticket.

The product repo is this workspace root (`linguazen`). A ticket that names product changes outside this tree HALTs. A ticket with `hitl` set HALTs too: it needs a person during the build.

Note the row's `plan_checkpoint`; this run is the orchestrator that honors it (step 3). `done_checkpoint` holds by design: this run never marks a ticket Done.

{% if workflow.mode == "interactive" %}
Show the user the ticket (ref, key, title, risk, checkpoints) and why it was chosen; wait for a yes or a different ref.
{% endif %}

The step is done when `find` resolves a startable ticket and `_bmad-output` is on the build branch.

## Next

Read fully and follow `{{ rendered("step-02-start.md") }}`.
