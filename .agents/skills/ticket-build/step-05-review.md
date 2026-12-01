# Step 5: Deep review

Produces a second, independent review of the build, its fixes committed, and the plan still `built`.

## Dispatch

Give the review to another fresh-context `general-purpose` subagent, never the one that built: a reviewer that remembers writing the code defends it. Launch it blocking, as in step 3. Brief it with only:

- the worktree's absolute path;
- the instruction: invoke the `bmad-build-auto` skill with `ticket <canonical ref> {{ workflow.review_depth }}` and run it to its end, asking nobody. The plan is already `built`, so the skill runs a follow-up review pass on the committed work and fixes what it finds;
- the reply wanted: the plan path, the final status, and the findings it fixed or deferred.

## Check

Read the plan file again, not the reply:

- `status` is `built`; anything else HALTs with the plan's result;
- `git status --porcelain` in the worktree is empty;
- `followup_review_recommended` is not `true`, and no `deferred` item has `severity: high`; either HALTs, quoted, since the review itself says the work is not settled.

The step is done when all three hold.

## Next

Read fully and follow `{{ rendered("step-04-verify.md") }}` for the second verify pass.
