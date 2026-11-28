---
name: bmad-build-auto-pre
description: >-
  Orchestrator preflight before one bmad-build-auto run: resolve project root,
  tickets.py and uv, clean git on a non-main branch, pick one ticket or intent,
  enforce refine/HITL/plan_checkpoint gates, emit the exact handoff invocation.
  Use when invoked by name, before bmad-build-auto, or for auto-build dispatch
  / preflight.
---

# bmad-build-auto-pre

Run these steps **in order**. On any failure: report `HALT: <reason>` and **stop**. Do **not** invoke `bmad-build-auto` unless the user explicitly asked for a full chain after a successful handoff.

`{project-root}` = nearest ancestor of the working directory that contains `_bmad/`.
`tickets.py` = `{project-root}/_bmad/method/scripts/tickets.py`.

Shell helpers (quote args; keep cwd unchanged unless noted):

```bash
uv run --no-project "{project-root}/_bmad/method/scripts/tickets.py" --project-root "{project-root}" <verb> …
```

## 1. Tooling

1. Resolve `{project-root}`. Missing `_bmad/` → `HALT: project-root not found`.
2. Confirm `tickets.py` exists → else `HALT: tickets.py missing`.
3. Confirm `uv` is on `PATH` → else `HALT: uv unavailable`.

## 2. Store

1. Resolve store: read `store` from `_bmad/custom/ticketing-store-config.toml` when present; otherwise treat as `repo`.
2. **Repo:** no extra sync. Use `tickets.py next` / `find` as elsewhere in this skill.
3. **Tracker** (any non-`repo` value): do **not** halt just because the store is a tracker.
   - Before auto-pick via `next` (no explicit user input): sync per `bmad-agent-po` `references/board.md` Tracker sync — run the store's `query` verb (starter / `read_store`), then `tickets.py mirror` with the JSON array on stdin — then `tickets.py next --synced`. Exit `2` without a prior sync → `HALT: sync tracker then rerun with --synced` (Sofia optional, not required).
   - Explicit ticket / plan path / free-form: `find` as in step 5; sync is not required for gates on `find`.
4. Exit `2` from `tickets.py`: treat by the error message (needs sync, wrong verb for this store). Do **not** map every exit `2` to “use Sofia”.

## 3. Git preflight

1. Working tree must be clean (`git status --porcelain` empty) → else `HALT: dirty working tree`.
2. `git add --refresh -- .` must succeed → else `HALT: version-control metadata not writable`.
3. Current branch must **not** be `main` or `master`. If it is, create or switch to a feature branch that fits the epic/intent (never push to `main`/`master`). Failure → `HALT: branch mismatch`.

## 4. Pick exactly one input

Prefer the user's explicit input. Accept **one** of:

| Shape         | How to treat it                                                                                            |
| ------------- | ---------------------------------------------------------------------------------------------------------- |
| Ticket        | Labeled as a ticket: `ticket <ref>`, a story/spike/bug ticket file path, or a title called out as a ticket |
| Existing plan | Path to a plan with recognized frontmatter `status`                                                        |
| Intent file   | Path to an unformatted intent file                                                                         |
| Free-form     | Bounded change request                                                                                     |

If none given: run `tickets.py next` (active initiative; on a tracker store use `next --synced` after step 2 sync). Take the **first** row in `ready_to_start`. Do **not** auto-pick `ready_to_refine` only. Empty → `HALT: nothing ready to start`.

Bare refs/titles **not** labeled as tickets are free-form intent, not tree tickets.

## 5. Resolve tickets

For a tree ticket: `tickets.py find <ref>`. Non-zero exit → `HALT: ticket not resolved`. Keep the JSON (`ref`, `plan`, `story_file`, `state`, checkpoints, hitl/refine signals).

## 6. Gates (do not dispatch)

- Needs refine or HITL → `HALT`: refine with `bmad-agent-po` (Sofia) or complete HITL, then re-run this skill.
- `plan_checkpoint` on a **refined** ticket whose story file is not human-approved → `HALT: plan_checkpoint; approve story file first`.
- `plan_checkpoint` on an **unrefined** entry → allow dispatch, but append `Halt after planning.` to the handoff.

`done_checkpoint` is enforced by `bmad-build-auto-post`, not here.

## 7. Handoff

Print the **exact** invocation and stop (unless the user already asked to run the chain):

- Ticket: `bmad-build-auto ticket <ref>`
- Plan / intent path / free-form: `bmad-build-auto` plus that input verbatim
- Append `Halt after planning.` when step 6 requires it
- Append route (`oneshot` / `full`) or review (`none` / `quick` / `thorough`) **only** if the user named them

Remind once:

- `bmad-build-auto` needs **blocking** subagents (never backgrounded).
- Chat prose is not proof of success; after the run, use `bmad-build-auto-post` and read plan frontmatter / `## Auto Run Result`.
