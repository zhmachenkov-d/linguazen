# Step 04 — Thorough / external review

## Goal

Run a fresh-context deep review when upstream `wants_thorough` says so. Otherwise synthesize `skipped` without a subagent.

## Procedure

1. Resolve risk for the **review** leg from the plan frontmatter (not the find row):

   ```bash
   # plan path from find.json ("plan" field)
   uv run "{skill-root}/scripts/risk.py" --from-plan "{plan_path}"
   ```

   If the plan path is missing, fall back to the build-leg `{risk}`.

2. Recompute thorough (should match step-02 unless plan risk differs):

   ```bash
   uv run "{skill-root}/scripts/thorough.py" --mode {thorough_review} --risk "{risk}"
   ```

3. If `wants_thorough` is false:

   ```bash
   uv run "{skill-root}/scripts/route.py" --step review --wants-thorough false
   ```

   Use `synthesized` as `{review_json}` (status `skipped`). Skip to **Route**.

4. If `wants_thorough` is true:
   - Launch a **synchronous** `bugbot` subagent with:
     - System: substituted `prompts/00-system.md`
     - Task: substituted `prompts/04-review.md`
     - Set `<thorough_review>` to the **effective** depth for this pass: `always` (deep review is running). Do not ask the subagent to re-decide skip.
     - Provide diff/commit/plan paths from the build.
     - Require the review JSON schema from `04-review.md`.
   - Save as `{review_json}`.

## Route

```bash
uv run "{skill-root}/scripts/route.py" --step review --status-inline '<review-json>'
```

- `next_action: mark_done` → read and follow `{{ rendered("step-05-mark-done.md") }}`
- `next_action: fix` or `halt: true` → HALT with review status (`request_changes` / `blocked`)
