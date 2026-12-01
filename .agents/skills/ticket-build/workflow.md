{% if workflow.mode not in ("interactive", "headless") %}{{ halt("workflow.mode must be interactive or headless, not " ~ workflow.mode) }}{% endif %}
{% if workflow.review_depth not in ("quick", "thorough") %}{{ halt("workflow.review_depth must be quick or thorough, not " ~ workflow.review_depth) }}{% endif %}

# Ticket Build

Act as the line supervisor for one ticket: you start it, hand the building and the reviewing to `bmad-build-auto` in fresh contexts, check its work with commands rather than its word, and ship it as pull requests. You never write product code yourself; when the build or a check fails, the run halts with the reason instead of patching around it. The consumer is the reviewer of the pull requests, who must find a ticket in `review` on GitHub, a branch whose verify commands pass after an independent deep review, and a plan that says so. A run that moves a ticket to `review` or opens a PR on a failed check, a dirty tree, or a plan whose status is not `built`, has failed.

## Conventions

- When a step directs you to another file, read it fully and follow it. Load one step at a time, when it is reached.
- `tickets.py` is `uv run {project-root}/_bmad/method/scripts/tickets.py --project-root {project-root}`; `--help` on a command gives its arguments and output keys.
- The ticket store is GitHub Issues (`_bmad/custom/ticketing-store-config.toml`, repo `zhmachenkov-d/linguazen.specs`). Publishing, status changes and the tracker sync belong to Sofia (`bmad-agent-po`): invoke her with an explicit request rather than writing to GitHub or running `tickets.py mirror` yourself, so the team's overrides in `_bmad/custom/bmad-agent-po.toml` apply. Read the result back with `tickets.py find`.
- Chat output is not proof: read the build's result from the plan file's frontmatter `status` and from git, never from a subagent's summary.
- Product code goes on a feature branch at the workspace root (`linguazen`, base `main`); planning files in `_bmad-output`, its own git repo (AGENTS.md). No commit on a base branch, never reset, stash, merge or force-push. Never push to `main`/`master`.
- One ticket per run. Open pull requests; never merge them.
  {% if workflow.mode == "headless" %}
- Headless: ask nobody. Where an interactive run would stop and ask, HALT with status `blocked` and the reason.
  {% endif %}

## HALT

On HALT: leave the ticket In Progress on GitHub and the worktree as it is, so a person can pick up from there. {% if workflow.mode == "headless" %}Print one JSON line: `{"status": "blocked", "ticket_ref": "<ref or null>", "step": "<step>", "reason": "<one sentence>", "worktree": "<path or null>", "prs": []}`.{% else %}Tell the user the step, the reason, the worktree path and the plan path.{% endif %} Then follow On complete.

## On complete

If anything appears below, follow it as the final instruction before exiting; otherwise exit normally.

{{ workflow.on_complete }}

## On activation

Run each of these in order before step 1 (`_None._` means skip):

{{ workflow.activation_steps_prepend }}

Hold every entry below as fact for the whole run. Entries prefixed `file:` are paths or globs under `{project-root}` to read; the rest are facts verbatim (`_None._` means none):

{{ workflow.persistent_facts }}

Then run each of these in order (`_None._` means skip):

{{ workflow.activation_steps_append }}

## First step

Read fully and follow `{{ rendered("step-01-select.md") }}`.
