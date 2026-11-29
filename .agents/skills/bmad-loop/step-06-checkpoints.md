# Step 06 — Human checkpoints

## Goal

Pause for human approval. Do not start the next ticket or epic until the user approves in chat.

## Kind

The calling step sets `{checkpoint_kind}` to one of: `plan` | `story` | `epic`.

## Procedure

### plan

Use when select returned `refine`, or the ticket has `plan_checkpoint` and must not build yet.

1. Launch a **synchronous** `generalPurpose` subagent with `prompts/00-system.md` + `prompts/06-plan-checkpoint.md`.
2. Present the JSON report to the user.
3. HALT with status `awaiting_approval` and blocking condition `plan-checkpoint: approve to continue`. Do **not** start the build.

### story

Use after mark-done / left_built when a human should review the committed unit (`done_checkpoint` or default pause).

1. Launch a **synchronous** `generalPurpose` subagent with `prompts/00-system.md` + `prompts/07-story-checkpoint.md`.
   Fill verify/review/commit/changed_files from prior step JSON.
2. Present the JSON report to the user.
3. HALT with status `awaiting_approval` and blocking condition `story-checkpoint: approve to continue the loop`. Do **not** select the next ticket in this turn.

### epic

Use when an epic boundary is reached.

1. Launch a **synchronous** `generalPurpose` subagent with `prompts/00-system.md` + `prompts/08-epic-boundary.md`.
   Set `<epic_ref>` to the epic slug/id. Gather ticket statuses via `{tickets_cli} status` for that epic.
2. Present the JSON report to the user.
3. HALT with status `awaiting_approval` and blocking condition `epic-boundary: approve before the next epic`. Do **not** dispatch tickets from the next epic.

## After resume

When the user later resumes with approval, continue from the appropriate step (build after plan approval; select after story approval; select/next epic only after epic approval). Do not invent approvals.
