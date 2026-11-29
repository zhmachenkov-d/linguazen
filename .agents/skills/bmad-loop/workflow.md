{% if workflow.mark_done not in ("auto", "never") %}{{ halt("workflow.mark_done must be auto or never, not " ~ workflow.mark_done) }}{% endif %}
{% if workflow.thorough_review not in ("never", "high-risk", "always") %}{{ halt("workflow.thorough_review must be never, high-risk, or always, not " ~ workflow.thorough_review) }}{% endif %}

# BMad Loop Workflow

**Goal:** Orchestrate the BMAD ticket-tree build loop: select → build (`bmad-build-auto`) → verify → thorough review when required → mark done / checkpoints.

**CRITICAL:** If a step directs you to another snapshot file, read it fully and follow it. No exceptions.

## Runtime placeholders

Resolve once at activation and keep for the run:

- `{project-root}` — nearest folder containing `_bmad/` (agent resolves)
- Script paths below already include this skill's directory (render binds skill-root)
- `{tickets_cli}` — `uv run {project-root}/_bmad/method/scripts/tickets.py --project-root {project-root}`
- `{mark_done}` — `{{ workflow.mark_done }}`
- `{thorough_review}` — `{{ workflow.thorough_review }}`
- `{build_skill}` — `{{ workflow.build_skill }}`
- `{max_tickets}` — `{{ workflow.max_tickets }}` (`0` = no limit)
- `{ticket_ref}` — `{{ workflow.ticket_ref }}` (empty = select from tree)
- `{verify_commands}` — workflow list below (also merge plan `## Verification` at verify time):

{% if workflow.verify_commands %}
{% for cmd in workflow.verify_commands %}- `{{ cmd }}`
{% endfor %}
{% else %}
_None configured in customize.toml — use the ticket plan's verification section when present._
{% endif %}

## HALT

To HALT with a final status and optional blocking condition:

1. Report the terminal `status` and reason to the user (JSON from the last step when available).
2. Follow **On Complete** below, then stop the workflow.

### On Complete

If anything appears below, follow it as the final terminal instruction before exiting; otherwise exit normally.

{{ workflow.on_complete }}

## Subagents

Using subagents when a step calls for them is mandatory. If you cannot, HALT with status `blocked` and blocking condition `no subagents`.

Launch subagents **synchronously** — wait for results in the same turn. Never use `run_in_background: true`. Never end your turn to await a completion notification.

Subagent types (fixed):

| Step                              | Type             |
| --------------------------------- | ---------------- |
| Build                             | `generalPurpose` |
| Verify                            | `generalPurpose` |
| Review (when thorough)            | `bugbot`         |
| Mark done (when `mark_done=auto`) | `generalPurpose` |
| Plan / story / epic checkpoints   | `generalPurpose` |

Do **not** use cloud agents or `best-of-n-runner` unless the user explicitly asks outside this workflow.

## Scripts (deterministic — prefer over LLM)

Run with `uv run` from any cwd; paths absolute:

- `{skill-root}/scripts/select.py`
- `{skill-root}/scripts/risk.py`
- `{skill-root}/scripts/thorough.py`
- `{skill-root}/scripts/invoke.py`
- `{skill-root}/scripts/route.py`

All scripts print a single JSON object on stdout. Do not re-implement their rules in prose.

## Prompt files

Verbatim templates under `{skill-root}/prompts/`. Prefix every LLM subagent with `00-system.md` after substituting placeholders, then the step prompt. Substitute real values for every `<…>` token.

## Conventions

- Never mark a ticket `done` except via step-05 when `{mark_done}` is `auto` and verify/review passed.
- Never auto-start the next epic after an epic-boundary checkpoint.
- Backlog tickets are never selected for build.
- Trust script JSON over memory for select / thorough / route / invoke.

## On Activation

### Step 1: Execute Prepend Steps

Execute each of these steps in order before proceeding (`_None._` means skip):

{{ workflow.activation_steps_prepend }}

### Step 2: Load Persistent Facts

Treat every entry below as foundational context you carry for the rest of the workflow run. Entries prefixed `file:` are paths or globs under `{project-root}` — load the referenced contents as facts. All other entries are facts verbatim (`_None._` means none):

{{ workflow.persistent_facts }}

### Step 3: Execute Append Steps

Execute each of these steps in order (`_None._` means skip):

{{ workflow.activation_steps_append }}

Activation is complete after all activation steps have run.

## Workflow Execution

Follow the step files in order. Read one step fully, execute it, then load the next step only when directed. Do not skip, reorder, or pre-load steps.

Track `{tickets_done_this_run}` starting at `0`. Stop when `{max_tickets}` is positive and `{tickets_done_this_run}` reaches it (after mark-done / left_built + optional story-checkpoint).

## First Workflow Step

Read fully and follow: `{{ rendered("step-01-select.md") }}`.
