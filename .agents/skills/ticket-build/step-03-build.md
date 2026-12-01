# Step 3: Build

Produces a built ticket: a plan with `status: built` and the build committed on the ticket branch.

## Dispatch

Give the build to a fresh-context `general-purpose` subagent. It starts with nothing of this run, which is the point: it builds from the ticket alone. Launch it blocking and wait for its reply in the same turn, never in the background: an unattended run has nobody to resume a turn that ended waiting for a notification. Brief it with only:

- the worktree's absolute path (the workspace root), where every command and edit happens;
- the instruction: invoke the `bmad-build-auto` skill with `ticket <canonical ref>` and run it to its end; it runs unattended, so ask nobody;
- the reply wanted: the plan file path and the final status it wrote.

When the ticket's row sets `plan_checkpoint`, add `Halt after planning.` to the instruction. Then {% if workflow.mode == "headless" %}HALT with the plan path: a person approves the plan.{% else %}show the user the plan and, on their yes, dispatch a fresh subagent the same way without that sentence; a no HALTs.{% endif %}

## Check

Don't take the reply's word. Read the plan file (`tickets.py find` gives its path in `plan`):

- frontmatter `status` is `built`; `blocked` or anything else HALTs with the plan's `## Auto Run Result` or blocking condition;
- `git status --porcelain` in the worktree is empty and the branch has commits beyond its base.

No plan file at all: HALT with the `bmad-build-auto-result-*.md` it left, if any.

The step is done when both checks pass.

## Next

Read fully and follow `{{ rendered("step-04-verify.md") }}`.
