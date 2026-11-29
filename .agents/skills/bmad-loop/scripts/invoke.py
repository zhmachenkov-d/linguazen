# /// script
# requires-python = ">=3.11"
# ///
"""Build the bmad-build-auto invocation line (upstream dispatch_invocation).

Prints ONLY JSON to stdout.
"""

from __future__ import annotations

import argparse
import json
import sys


def dispatch_invocation(
    skill: str, ref: str, *, thorough: bool = False, plan_halt: bool = False
) -> str:
    """Port of bmad-loop tickets_source.dispatch_invocation."""
    line = f"/{skill} ticket {ref}"
    if thorough:
        line += " thorough"
    if plan_halt:
        line += " Halt after planning."
    return line


def _emit(obj: dict, code: int = 0) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(add_help=True)
    p.add_argument("--skill", default="bmad-build-auto")
    p.add_argument("--ref", required=True)
    p.add_argument("--thorough", action="store_true")
    p.add_argument("--plan-halt", action="store_true")
    args = p.parse_args(argv)
    skill = args.skill.strip().lstrip("/")
    ref = args.ref.strip()
    if not skill or not ref:
        _emit({"error": "skill and ref are required"}, 2)
    invocation = dispatch_invocation(
        skill, ref, thorough=args.thorough, plan_halt=args.plan_halt
    )
    _emit(
        {
            "invocation": invocation,
            "skill": skill,
            "ref": ref,
            "thorough": args.thorough,
            "plan_halt": args.plan_halt,
        }
    )


if __name__ == "__main__":
    main()
