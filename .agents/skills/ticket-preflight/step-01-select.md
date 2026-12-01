# Step 1: Select the ticket

Produces one resolved ticket: its ref, `find` output, state, and why it was chosen.

## Sync

Bring the planning repo up to date: `scripts/repos.sh sync`. A non-zero exit names uncommitted changes or a failed fast-forward; never reset, stash or merge to force them. {% if workflow.mode == "headless" %}HALT with status `blocked` and the repos it names.{% else %}Show the user what it names and wait.{% endif %}

The ticket store is configured in `_bmad/custom/ticketing-store-config.toml`. With a tracker (GitHub Issues), run the Tracker sync in Sofia's `board.md` first, so `next` sees remote state, and pass `--synced` to `next`.

## Choose

{% if workflow.ticket_ref %}
The ticket is `{{ workflow.ticket_ref }}`: resolve it with `tickets.py find {{ workflow.ticket_ref }}` (pass the epic folder first when the ref is a bare entry id). A non-zero exit: HALT with status `blocked` and find's error.
{% else %}
{{ workflow.selection }}

Resolve the pick with `tickets.py find` on its row's `ref`. Nothing left to pick: report "nothing to prepare" with the blocked rows and their reasons, and stop.
{% endif %}

A ticket that is done, dropped, in progress or in review is not prepared again: report its state and stop. One already prepared (leaf `refined: true`) still runs the next steps: the check confirms it, and a ticket that went stale since gets fixed. Non-empty `problems`, `drift`, `unpinned_after`, `undeclared_after` or `order_conflict` on its rows become findings for step 2.

{% if workflow.mode == "interactive" %}
Show the user the ticket (ref, title, state, risk), why it was chosen, and the blocked rows skipped; wait for a yes or a different ref.
{% endif %}

The step is done when `find` resolves the ticket and its state allows preparation.

## Next

Read fully and follow `{{ rendered("step-02-review.md") }}`.
