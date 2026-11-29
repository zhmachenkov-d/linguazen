# Step 02 — Build ticket

## Goal

Build `{ticket_ref}` with `{build_skill}` (`bmad-build-auto`). Do not mark done. Do not run the outer reviewer's job.

## Procedure

1. Resolve risk for the build leg:

   ```bash
   {tickets_cli} find {ticket_ref} > "{loop_tmp}/find.json"
   uv run "{skill-root}/scripts/risk.py" --from-find "{loop_tmp}/find.json"
   ```

   Keep `{risk}` from the result.

2. Decide thorough:

   ```bash
   uv run "{skill-root}/scripts/thorough.py" --mode {thorough_review} --risk "{risk}"
   ```

   Keep `{wants_thorough}` (boolean). Persist it for step-04.

3. Build invocation (add `--plan-halt` only when this is an unrefined plan-checkpoint planning leg — normally omit):

   ```bash
   uv run "{skill-root}/scripts/invoke.py" --skill {build_skill} --ref {ticket_ref} $( [ "{wants_thorough}" = "true" ] && echo --thorough )
   ```

   Keep `{invocation}` (e.g. `/bmad-build-auto ticket 1.2 thorough`).

4. Launch a **synchronous** `generalPurpose` subagent with:
   - System: substituted `prompts/00-system.md`
   - Task: substituted `prompts/02-build.md` where:
     - Step 3 uses the exact `{invocation}` / skill call for `{ticket_ref}` (run the `bmad-build-auto` skill for that ticket; if `{wants_thorough}` then pass review selection `thorough`)
     - `<build_checks>` = any checks from the ticket/plan
     - `<commit_policy>` = follow `bmad-build-auto` (do not invent a separate commit policy; do not mark done)
   - Require the build JSON schema from `02-build.md`.

5. Save the subagent JSON as `{build_json}`.

## Route

```bash
uv run "{skill-root}/scripts/route.py" --step build --status-inline '<build-json>'
```

- `next_action: verify` → read and follow `{{ rendered("step-03-verify.md") }}`
- `halt: true` → HALT with build status (`failed` / `blocked`)
