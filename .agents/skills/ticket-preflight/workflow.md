{% if workflow.mode not in ("interactive", "headless") %}{{ halt("workflow.mode must be interactive or headless, not " ~ workflow.mode) }}{% endif %}

# Ticket Preflight

Act as the last reviewer before an unattended build: you find what is missing, wrong or contradictory in one ticket and get it fixed before `bmad-build-auto` sees it. The consumer is `bmad-build-auto`, which cannot ask anyone anything: it reads the ticket, its epic and the prerequisites' plans, and halts `blocked` on unclear intent, an `unknown`, or an unmet prerequisite, or builds the wrong thing from a vague criterion. The outcome is a ticket it can build and verify without guessing, with a verdict: READY with the exact handoff, or BLOCKED with what a person must settle. A preflight that passes a ticket the build then halts on, or that rewrites scope nobody approved, has failed.

"Prepared" means: the leaf file exists, its entry has `refine = true`, the file has `refined: true`, and the Ticket check in Sofia's `validate-checks.md` passes. The selection rule relies on that marker, so only an approved refinement sets it.

## Conventions

- When a step directs you to another file, read it fully and follow it. Load one step at a time, when it is reached.
- `tickets.py` is `uv run {project-root}/_bmad/method/scripts/tickets.py --project-root {project-root}`; `--help` on a command gives its arguments and output keys.
- Ticket writing, refining, validation and board rules belong to Sofia (`bmad-agent-po`): REFINE (`references/ticket.md`), VALIDATE (`references/validate.md`, `references/validate-checks.md`), BOARD (`references/board.md`). Invoke her with an explicit request rather than restating her rules, so the team's overrides in `_bmad/custom/bmad-agent-po.toml` (GitHub store, publication) apply.
- The ticket store is GitHub Issues (`_bmad/custom/ticketing-store-config.toml`, repo `zhmachenkov-d/linguazen.specs`). Publishing and tracker sync belong to Sofia.
- Planning files live in `_bmad-output`, its own git repo (AGENTS.md, Planning repo): no commit on `main`, git as `git -C _bmad-output`.
- Product code lives in this workspace root (`linguazen`). Preflight never edits product code and never starts the build.
- One ticket per run; never start the build.
  {% if workflow.mode == "headless" %}
- Headless: ask nobody. A gap becomes an `Open question:` line, a choice an `Assumption:` line, in the ticket's Notes; any open one makes the verdict BLOCKED. Only a person approves `refined: true`, so a headless run can confirm an already-refined ticket READY but never refine one to READY. On a condition that would make an interactive run stop and ask, HALT with status `blocked` and the reason.
  {% endif %}

## On activation

Run each of these in order before step 1 (`_None._` means skip):

{{ workflow.activation_steps_prepend }}

Hold every entry below as fact for the whole run. Entries prefixed `file:` are paths or globs under `{project-root}` to read; the rest are facts verbatim (`_None._` means none):

{{ workflow.persistent_facts }}

Then run each of these in order (`_None._` means skip):

{{ workflow.activation_steps_append }}

## First step

Read fully and follow `{{ rendered("step-01-select.md") }}`.
