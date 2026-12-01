# Step 2: Start

Produces a published ticket In Progress on GitHub, mirrored, and a clean feature branch at the workspace root.

## Tracker

Invoke `bmad-agent-po` with an explicit request: start `<ref>` — publish it if it has no tracker key, confirm it is unassigned, move it to In Progress (`[tickets.status].in-progress`), and mirror. Asking her rather than writing to GitHub yourself keeps the team's store overrides in force. Then read `tickets.py find <ref>` again: no `tracker_id`, or a `tracker_status` other than In Progress, HALTs with what she reported.

## Branch

The worktree is the workspace root `{project-root}`. It must be clean and on `main`; otherwise HALT. The branch is `<ref>_<slug>`, with `<ref>` sanitized (dots to hyphens) and the slug a few kebab-case words from the title (e.g. `1-2_add-deck-list`).

Run at the root: `git fetch --prune origin && git switch -c <branch> --no-track origin/main && git push -u origin <branch>`.

A local or remote branch of that name that already exists HALTs: another run may own it.

The step is done when `find` shows In Progress and `git status --porcelain` is empty at the root on its ticket branch.

## Next

Read fully and follow `{{ rendered("step-03-build.md") }}`.
