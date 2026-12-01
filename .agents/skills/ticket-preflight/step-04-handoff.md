# Step 4: Handoff

Produces the verdict and the committed ticket.

## Confirm

Run the Ticket check again (section Ticket of `references/validate-checks.md`, fresh-context subagent) on the refined file. A failure goes back to `{{ rendered("step-03-refine.md") }}` with its findings; after the second failed round, the verdict is BLOCKED.

READY needs all of: the check passes, the leaf has `refined: true`, the entry has `refine = true`, no `Open question:` or `unknown` is left, and every prerequisite is done or in review. Anything less is BLOCKED.

## Commit

Commit the changed planning files in `_bmad-output`: when it is on `main`, first cut `docs/<initiative>-preflight-<ref>` from freshly pulled `main` and switch to it. One commit, Conventional Commits with the initiative as scope, e.g. `docs(<initiative>): refine <ref> for build`.
{% if workflow.mode == "interactive" %}
Then offer to push with `-u` and open the PR with `gh pr create` from `_bmad-output`; both are a separate yes.
{% else %}
Do not push.
{% endif %}

## Verdict

{% if workflow.mode == "headless" %}
Print one JSON line and stop: `{"status": "ready" | "blocked", "ticket_ref": "<ref>", "reason": "<one sentence>", "questions": ["<open question>", ...], "handoff": "bmad-build-auto <ref>" | null}`.
{% else %}
Tell the user the verdict. READY: the ticket file's path, the commit, and the exact handoff `bmad-build-auto <ref>`, without starting it. BLOCKED: what is left and who settles it.
{% endif %}

Workflow complete.
