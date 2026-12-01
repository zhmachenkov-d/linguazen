---
name: ticket-preflight
description: 'Reviews and refines one ticket so bmad-build-auto can build it unattended. Use when the user says "preflight ticket", "prepare the next ticket", "prep <ref> for build-auto" or "is <ref> ready for build-auto". Not for writing, refining or validating tickets on request; use bmad-agent-po.'
---

Run the following command exactly once without changing the current working directory.

Replace `{project-root}` with the nearest folder containing `_bmad/`, from the working directory upward.
Replace `{skill-root}` with the absolute path to this skill's directory.

```bash
uv run --no-cache "{project-root}/_bmad/scripts/render_skill.py" --project-root "{project-root}" --skill "{skill-root}"
```

- When the invocation names a ticket (a ref such as `2.3`, a tracker key such as `#12`, a ticket file name or title), append `--set workflow.ticket_ref=<ref>` to the command.
- When the invocation says `headless`, `autonomous` or `unattended`, or comes from an orchestrator, append `--set workflow.mode=headless`; otherwise the mode is `interactive`.
- The command prints the skill's workflow: follow it. `HALT: <reason>`: report the reason and stop.
- If the script does not exist, BMad is not set up in this project yet. Offer to set it up using `bmad` skill, then run the command again. If you do not have the `bmad` skill, offer to install it first.
- On any other output or failure, including `uv` being unavailable, report the command output and stop. Do not run any workflow source directly.
