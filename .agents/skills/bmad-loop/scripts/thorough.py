# /// script
# requires-python = ">=3.11"
# ///
"""Whether a ticket session gets the thorough review (upstream bmad-loop rule).

Prints ONLY JSON to stdout.
"""

from __future__ import annotations

import argparse
import json
import sys

THOROUGH_ALWAYS = "always"
THOROUGH_HIGH_RISK = "high-risk"
THOROUGH_NEVER = "never"
THOROUGH_MODES = frozenset({THOROUGH_NEVER, THOROUGH_HIGH_RISK, THOROUGH_ALWAYS})
RISK_HIGH = "high"


def wants_thorough(thorough_review: str, risk: str) -> bool:
    """Port of bmad-loop tickets_source.wants_thorough.

    every ticket under ``always``, a ``high`` risk one under ``high-risk``,
    none under ``never``.
    """
    if thorough_review == THOROUGH_ALWAYS:
        return True
    return thorough_review == THOROUGH_HIGH_RISK and risk.strip().lower() == RISK_HIGH


def _emit(obj: dict, code: int = 0) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(add_help=True)
    p.add_argument(
        "--mode",
        required=True,
        help="never | high-risk | always",
    )
    p.add_argument(
        "--risk",
        default="",
        help="Ticket or plan risk string (high triggers thorough under high-risk mode)",
    )
    args = p.parse_args(argv)
    mode = args.mode.strip().lower()
    if mode not in THOROUGH_MODES:
        _emit(
            {
                "error": f"mode must be one of {sorted(THOROUGH_MODES)}",
                "mode": args.mode,
            },
            2,
        )
    want = wants_thorough(mode, args.risk)
    _emit({"wants_thorough": want, "mode": mode, "risk": args.risk})


if __name__ == "__main__":
    main()
