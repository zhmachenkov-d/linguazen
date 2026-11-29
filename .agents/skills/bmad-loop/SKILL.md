---
name: bmad-loop
description: >-
  Orchestrates the BMAD ticket-tree build loop: select next ticket, build with
  bmad-build-auto, verify, optional thorough review, mark done, and human
  checkpoints. Use when invoked by name (bmad-loop), or when asked to run an
  unattended ticket loop / orchestrate ready tickets.
---

Run the following command exactly once without changing the current working directory.

Replace `{project-root}` with the nearest folder containing `_bmad/`, from the working directory upward.
Replace `{skill-root}` with the absolute path to this skill's directory.

```bash
uv run --no-cache "{project-root}/_bmad/scripts/render_skill.py" --project-root "{project-root}" --skill "{skill-root}"
```

- When the invocation names `mark_done` (`auto` or `never`), append `--set workflow.mark_done=<value>` to the command.
- When the invocation names `thorough_review` (`never`, `high-risk`, or `always`), append `--set workflow.thorough_review=<value>` to the command.
- When the invocation names a ticket ref to process first, append `--set workflow.ticket_ref=<ref>` to the command.
- When the invocation names `max_tickets`, append `--set workflow.max_tickets=<int>` to the command.
- The command prints the skill's workflow: follow it. `HALT: <reason>`: report the reason and stop.
- If the script does not exist, BMad is not set up in this project yet. Offer to set it up using `bmad` skill, then run the command again. If you do not have the `bmad` skill, offer to install it first.
- On any other output or failure, including `uv` being unavailable, report the command output and stop. Do not run any workflow source directly.
