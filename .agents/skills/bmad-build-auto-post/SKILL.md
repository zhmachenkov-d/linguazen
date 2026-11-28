---
name: bmad-build-auto-post
description: >-
  Orchestrator finalize after one bmad-build-auto run: read plan status and
  Auto Run Result, route blocked/ready-for-dev/built, contract-verify built
  work, mark done (repo: tickets.py mark; tracker: write+mirror+plan edit),
  then ask before follow-up review or PR.
  Use when invoked by name, after bmad-build-auto, or to accept/finalize an
  unattended build.
---

# bmad-build-auto-post

Run these steps **in order**. Chat output from the build session is **not** proof of success.

`{project-root}` = nearest ancestor of the working directory that contains `_bmad/`.
`tickets.py` = `{project-root}/_bmad/method/scripts/tickets.py`.

```bash
uv run --no-project "{project-root}/_bmad/method/scripts/tickets.py" --project-root "{project-root}" <verb> …
```

## 1. Resolve the plan

Need the same ticket ref or plan path used for the run. If missing, ask once.

- Ticket: `tickets.py find <ref>` → open absolute `plan` path. Non-zero → `HALT: ticket not resolved`.
- Plan path: open that file.
- If no plan: look for `{output_folder}/{active_initiative}/bmad-build-auto-result-*.md` (or under `{output_folder}/` with no initiative). Treat as blocked/fallback.

Read **only** YAML frontmatter and `## Auto Run Result` (plus `deferred:` in frontmatter).

## 2. Route by `status`

### `blocked` (or fallback result file)

Report `blocked_reason` / Blocking condition. Do **not** `mark done`.

Recovery hints:

- `intent gap`: plan may have a sibling `.patch`; if the patch matches intent → `git apply`, set plan resume status (repo: `tickets.py mark <ref> in-review`; tracker: edit plan frontmatter to `in-review`, and `write`+`mirror` if the board should move), re-dispatch; if wrong → fix intent, set `draft` the same store-aware way (or delete stub plan), re-dispatch.
- Other blocks: fix cause, then clear blocked fields — repo: `tickets.py mark <ref> <resume-status>`; tracker: edit plan frontmatter (and `write`+`mirror` when the tracker item must move) — or delete a frontmatter-only stub and start fresh. Never call `mark` on a tracker store.
- `blocked plan supplied` / `dropped plan supplied`: do not overwrite; clear or drop deliberately first.

Stop.

### `ready-for-dev`

Planning halt (`Halt after planning.`). Summarize the plan; wait for human approval. Do **not** `mark done`. On approval, hand off `bmad-build-auto` on the same ticket/plan to implement.

### `built`

Continue to step 3.

### `done`

Follow-up review already preserved `done`. Report; skip mark. Still offer deferred / follow-up / PR / retrospective as below when relevant.

### Anything else (`draft`, `in-progress`, `in-review`, …)

Report status and stop — run is not terminal for accept.

## 3. Contract verify (`built` only)

All must pass; else `HALT: verify failed — <detail>` (do **not** mark done):

1. Frontmatter `status` is `built` and matches `## Auto Run Result`.
2. `baseline_revision` present (commit SHA or `NO_VCS`).
3. With VCS: `git diff --stat <baseline_revision>..HEAD` is non-empty (plan-only / operator-park exceptions: say so and stop for human judgment).
4. Working tree clean after the build-auto local commit.

Do **not** invent project test commands.

## 4. Mark done

Skip this step for non-ticket work (no tree `ref` / empty frontmatter `ticket`).

Resolve store as in `bmad-build-auto-pre` (`store` from `_bmad/custom/ticketing-store-config.toml`, else `repo`).

On verify pass for a tree ticket:

1. If the entry has `done_checkpoint` (from `find` / `next` row): report it, ask for approval to continue, and **wait**. On no → stop without marking.
2. Otherwise (default): mark immediately — no ask.

**Repo store:**

```bash
uv run --no-project "{project-root}/_bmad/method/scripts/tickets.py" --project-root "{project-root}" mark <ref> done
```

Failure → `HALT: mark done failed`.

**Tracker store** (any non-`repo`): do **not** call `mark` (it exits `2`). Instead:

1. Run the store's `write` verb to transition the item to `[tickets.status].done` (verbs from the store starter / `read_store` — same pattern as `bmad-agent-po` `references/board.md` Status).
2. `tickets.py mirror` with stdin JSON including `ref` (or `tracker_id`) and `tracker_status: done`.
3. Set plan frontmatter `status: done` by editing the plan file (required: `mark` will not write it).

Failure on `write` / `mirror` / plan edit → report and stop; do not retry with `mark`.

## 5. Deferred findings

If frontmatter `deferred:` is non-empty, list summaries. Offer to file tickets — **create nothing** without explicit yes. Optionally note frontmatter `risk`.

## 6. Follow-up review (ask first)

If `followup_review_recommended: true`, ask whether to run another `bmad-build-auto` on the **same** ticket/plan (fresh review pass). Run it only on explicit yes. After that pass finishes, re-enter this skill (or re-read status); do not assume success from chat.

## 7. PR (ask first)

Ask whether to open a PR. On yes only:

1. Confirm branch is not `main`/`master`.
2. Push the feature branch (`-u` if needed).
3. `gh pr create` into `main` (never push commits onto `main`/`master`).

## 8. Epic boundary

If the epic’s tickets are all `built` / `done` / `dropped` (from `tickets.py status` or find context), recommend `bmad-retrospective` for that epic.

## Summary to the user

One short report: final status, mark-done result, deferred count, whether follow-up/PR were offered, and any HALT reason.
