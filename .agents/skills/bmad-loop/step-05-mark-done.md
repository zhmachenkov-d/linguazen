# Step 05 — Mark done (or leave built)

## Goal

Mark the ticket done only when policy allows. Otherwise leave `built`.

## Procedure

1. Gate (deterministic):

   ```bash
   uv run "{skill-root}/scripts/route.py" --step mark_done_gate \
     --mark-done-mode {mark_done} \
     --verify-status '<verify.status>' \
     --review-status '<review.status>'
   ```

2. If `mark: false` and `result_status: left_built`:
   - Optionally still launch a `generalPurpose` subagent with `prompts/00-system.md` + `prompts/05-mark-done.md` **only** to compute `unblocked_tickets` reporting — or synthesize:
     ```json
     {
       "status": "left_built",
       "ticket_ref": "{ticket_ref}",
       "mark_done_mode": "{mark_done}",
       "previous_status": "built",
       "new_status": "built",
       "unblocked_tickets": [],
       "reason": "mark_done=never",
       "next_action": "checkpoint"
     }
     ```
   - Save as `{mark_json}`. Skip the mark CLI.

3. If `mark: true`:
   - Launch a **synchronous** `generalPurpose` subagent with substituted `prompts/00-system.md` + `prompts/05-mark-done.md`, instructing it to run:
     ```bash
     {tickets_cli} mark {ticket_ref} done
     ```
     and return the mark-done JSON schema. Save as `{mark_json}`.

4. Increment `{tickets_done_this_run}` by 1 after a successful `done` or `left_built`.

## Route

```bash
uv run "{skill-root}/scripts/route.py" --step mark_done --status-inline '<mark-json>'
```

- Prefer story-checkpoint when the ticket/find row has `done_checkpoint`, or always pause for human review of the completed unit: read and follow `{{ rendered("step-06-checkpoints.md") }}` with kind `story`.
- If an epic is finished (all tickets `built`/`done`/`dropped` and this run committed work in it), after the story checkpoint (or instead, if no story checkpoint), use checkpoint kind `epic`.
- If `{max_tickets}` > 0 and `{tickets_done_this_run}` >= `{max_tickets}` → after checkpoint HALT (do not loop).
- If `next_action: continue_loop` and under the max → clear `{ticket_ref}` pin if it was only for one ticket, then read and follow `{{ rendered("step-01-select.md") }}`.
- `halt: true` → HALT
