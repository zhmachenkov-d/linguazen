# Step 3: Refine

Produces the ticket refined to full criteria, with every finding resolved, recorded, or turned into a question.

Invoke `bmad-agent-po` with: "refine <ref>", the findings from step 2, and the instruction to apply the fixes, put the suggestions and asks to the user, and run her self-review. She pulls the leaf file when there is none, sets `refine = true` on the entry, writes full criteria per the type's template, handles a `Source conflict:`, and keeps the file and entry equal on `title`, `after` and `hitl`. When the store is a tracker and the ticket is published, her refinement updates the same remote item (`board.md`, Publish and Tracker sync).
{% if workflow.mode == "headless" %}
Invoke her headless: she records gaps as `Open question:` and choices as `Assumption:` lines and leaves `refined` as it was. A ticket that was `refined: true` and needed only fix-findings stays refined; anything else ends BLOCKED in step 4.
{% else %}
The user settles each ask and approves the refined ticket; on that approval she sets `refined: true`. A user who declines a suggestion gets a dated `Decision:` line so the next preflight does not raise it again.
{% endif %}

The step is done when no ask-finding is open without an `Open question:` line, and `tickets.py find` on the ticket shows no `drift`.

## Next

Read fully and follow `{{ rendered("step-04-handoff.md") }}`.
