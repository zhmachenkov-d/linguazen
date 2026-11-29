# bmad-loop pipeline

Deterministic rules live in `{skill-root}/scripts/`. This file is an index, not a second source of truth.

## Flow

1. **Select** — `tickets.py next` + `status` → `select.py` → build | refine | stop
2. **Build** — `risk.py --from-find` → `thorough.py` → `invoke.py` → `bmad-build-auto` subagent
3. **Verify** — verify subagent (no code changes)
4. **Review** — `risk.py --from-plan` → `thorough.py`; if wants_thorough → `bugbot`, else skipped via `route.py`
5. **Mark done** — `route.py --step mark_done_gate`; mark only when `mark_done=auto`
6. **Checkpoints** — plan / story / epic → HALT for human approve

## Scripts

| Script        | Responsibility                                                    |
| ------------- | ----------------------------------------------------------------- |
| `thorough.py` | Upstream `wants_thorough(mode, risk)`                             |
| `risk.py`     | Risk from find JSON or plan frontmatter                           |
| `select.py`   | Next ready ticket; backlog excluded                               |
| `invoke.py`   | `/bmad-build-auto ticket <ref> [thorough] [Halt after planning.]` |
| `route.py`    | next_action / halt / synthesize skipped review                    |

## Defaults

- `mark_done`: `never`
- `thorough_review`: `high-risk` (thorough only when risk is `high`)
- `max_tickets`: `1`

## Board statuses

- Successful build-auto ends at plan status `built` (board: review).
- `done` only via `tickets.py mark <ref> done` when policy is `auto`.
