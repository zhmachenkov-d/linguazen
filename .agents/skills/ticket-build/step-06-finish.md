# Step 6: Finish

Produces the code PR, the ticket in `review` on GitHub, and the planning PR, in that order: the ticket moves to `review` only once its code is up for review, so a failed push never leaves it there without a PR. Done is a person's call after the merge.

## Code PR

From the worktree (workspace root), push the ticket branch and open the PR with `gh pr create --base main`. Title in Conventional Commits, e.g. `feat(<scope>): <ticket title in the imperative>` — no tracker-key prefix. Body:

- **Summary** — what changed and why, from the plan's intent and the ticket;
- **Test plan** — every verify command that passed, and the plan's manual checks;
- **Related issues** — the GitHub issue number and link when published (`Closes #n` when the PR should close it on merge).

An open PR for the branch already: update nothing, report its URL.

## Review status

Invoke `bmad-agent-po` with an explicit request: move `<ref>` to review (`[tickets.status].review`) and mirror. Then `tickets.py find <ref>` must show `review`; otherwise HALT with what she reported.

## Planning PR

In `_bmad-output`, on the build branch, commit the plan and the mirrored ticket files in one commit, `docs(<initiative>): build <ref>`, push with `-u`, and open the PR with `gh pr create` from `_bmad-output`. Nothing changed there: skip it.

The step is done when the code PR is open, `find` shows `review`, and the planning PR is open or had nothing to carry.

## Report

{% if workflow.mode == "headless" %}
Print one JSON line: `{"status": "in-review", "ticket_ref": "<ref>", "reason": "<one sentence>", "worktree": "<path>", "prs": ["<url>", ...]}`.
{% else %}
Tell the user the ticket, the PR links (Done is theirs to set after the merge), and any deferred review findings worth a follow-up ticket. After the merge, switch back to `main` at the root, pull `--ff-only`, and delete the local and remote feature branch per `.cursor/rules/git-workflow.mdc`.
{% endif %}

Then follow On complete. Workflow complete.
