# Step 03 — Verify build

## Goal

Check acceptance criteria and repository health for `{ticket_ref}`. Do not modify code.

## Procedure

1. Collect verify commands:
   - Every entry from workflow `{verify_commands}`
   - Any commands listed under the ticket plan's `## Verification` (from `find` → `plan` path)
   - Substitute into `<verify_commands>` as a readable list

2. Launch a **synchronous** `generalPurpose` subagent with:
   - System: substituted `prompts/00-system.md`
   - Task: substituted `prompts/03-verify.md`
   - Inputs: `{ticket_ref}`, build summary/diff/commit from step-02, plan path from find
   - Require the verify JSON schema from `03-verify.md` (`status`: `pass`|`fail`|`blocked`)

3. Save as `{verify_json}`.

## Route

```bash
uv run "{skill-root}/scripts/route.py" --step verify --status-inline '<verify-json>'
```

- `next_action: review` → read and follow `{{ rendered("step-04-review.md") }}`
- `halt: true` → HALT with verify status
