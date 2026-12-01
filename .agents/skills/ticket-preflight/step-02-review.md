# Step 2: Review

Produces the findings list for the ticket, each sorted into fix (mechanical), suggest (with reason), or ask (a person decides), and each citing where it comes from.

## Independent checks

Give each check a fresh-context subagent, in parallel, with the paths it needs; they judge better without your reading of the ticket. Read the ticket (its leaf file, else its entry) and its epic file yourself first, to brief them.

- **Ticket check** — section Ticket of Sofia's `references/validate-checks.md` on the ticket and its epic file, per her `references/validate.md`.
- **Review lenses** — `bmad-review` with the adversarial and verification-gaps lenses on the ticket file, its epic file as context.
- **Build intake** — would `bmad-build-auto` start and finish without guessing? Its intake is `step-01-clarify-and-route.md` in `.agents/skills/bmad-build-auto/`. Check: `find` shows no `unknown` and no `drift`; every `after` prerequisite is done or in review; `hitl` is absent or the Description names the human step; `risk` is set, and a high one names in Notes a check beyond the criteria (high risk forces a thorough review in the build, per `_bmad/custom/bmad-build-auto.toml` when that override exists); every References line opens; the product repo is this workspace root (`linguazen`) and the code the ticket touches there agrees with the ticket; finished siblings' plans show nothing the ticket now contradicts. A ticket that names product changes outside this tree HALTs as out of scope for this project.

## Party mode

Then hunt for holes, inconsistencies and inaccuracies the checks missed: invoke `bmad-party-mode --mode subagent` with the cast {{ workflow.party_cast }}, adding the UX designer when the ticket is user-facing. Give the room the ticket and epic paths, the product repo (workspace root) and touched code paths, and the findings so far, with the brief: find gaps, contradictions with the epic, architecture, code or a recorded `Decision:` line, criteria that are wrong, untestable or pass a wrong build, missing failure paths and edge cases; every claim cites its source; do not repeat a listed finding or a suggestion a `Decision:` line declined.
{% if workflow.mode == "headless" %}
Run at most {{ workflow.party_rounds }} rounds, without questions to the user.
{% else %}
The user sits in the room and may steer or end it.
{% endif %}

Check each party claim against the source it cites before it joins the findings; a claim with no source, or one its source does not bear out, is dropped.

The step is done when every finding from the checks and the party is deduplicated, sorted, and sourced.

## Next

Read fully and follow `{{ rendered("step-03-refine.md") }}`.
