# Step 4: Verify

Produces a pass, or a HALT naming the first failing command. This step runs twice: after the build, and again after the review, which may have changed the code.

## Commands

The commands are these team commands, in order (`_None._` means none):

{{ workflow.verify_commands }}

then each command in the plan's `## Verification` → `**Commands:**` list, read fresh from the plan file now, since the review may have edited it. Skip duplicates. No command from either source: HALT with `no verify commands`, since an unchecked build must not ship.

Run each in the worktree, one at a time, and keep its exit code and the tail of its output. Any non-zero exit HALTs with the command and that tail; don't fix, retry with other flags or skip it, so the failure reaches a person unchanged. A manual check in the plan (no command) is not run; list it for the PR's test plan.

After the last command, `git status --porcelain` must still be empty; a command that changes tracked files (a formatter, a codegen) HALTs, naming the files.

The step is done when every command exits 0 and the tree is clean.

## Next

First pass (no review yet): read fully and follow `{{ rendered("step-05-review.md") }}`.
Second pass (after the review): read fully and follow `{{ rendered("step-06-finish.md") }}`.
