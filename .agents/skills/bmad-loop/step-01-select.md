# Step 01 — Select next ticket

## Goal

Choose exactly one ticket to process, or halt when none are ready.

## Procedure

1. If `{ticket_ref}` is non-empty (pinned by invocation):
   - Set select JSON to:
     ```json
     {
       "status": "selected",
       "ticket_ref": "<pinned>",
       "ticket_status": "",
       "reason": "pinned by workflow.ticket_ref",
       "excluded_backlog": [],
       "next_action": "build",
       "questions": []
     }
     ```
   - Confirm with `{tickets_cli} find {ticket_ref}` that the ticket exists. If find fails, HALT `blocked`.
   - If find shows the ticket still needs refine (`refine` and not `refined`), set `next_action` to `refine`.
   - Skip to **Route**.

2. Otherwise run and save JSON files under a unique temp directory `{loop_tmp}`:

   ```bash
   {tickets_cli} next > "{loop_tmp}/next.json"
   {tickets_cli} status > "{loop_tmp}/status.json"
   ```

   Then:

   ```bash
   uv run "{skill-root}/scripts/select.py" --next "{loop_tmp}/next.json" --status "{loop_tmp}/status.json"
   ```

   Use that stdout as the select JSON. Do **not** launch an explore subagent when the script returns `selected` or `no_ticket`.

3. Launch an `explore` subagent **only** if select.py returns `status: blocked` or the tickets CLI / script fails to parse. Give it `prompts/00-system.md` + `prompts/01-select-ticket.md` with the raw tree/status pasted into the placeholders, and require the select JSON schema from that prompt.

## Route

```bash
uv run "{skill-root}/scripts/route.py" --step select --status-inline '<select-json>'
```

- `next_action: build` → set `{ticket_ref}` from select JSON; read and follow `{{ rendered("step-02-build.md") }}`
- `next_action: refine` → set `{ticket_ref}`; read and follow `{{ rendered("step-06-checkpoints.md") }}` with checkpoint kind `plan` (refine / plan-checkpoint path)
- `halt: true` → HALT with the select JSON status (`no_ticket` / `blocked`)
