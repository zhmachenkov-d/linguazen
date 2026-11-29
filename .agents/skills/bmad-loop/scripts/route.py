# /// script
# requires-python = ">=3.11"
# ///
"""Pipeline next_action / halt from step status JSON (deterministic).

Prints ONLY JSON to stdout.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def route_select(doc: dict) -> dict:
    status = doc.get("status")
    next_action = doc.get("next_action")
    if status == "selected" and next_action in ("build", "refine"):
        return {
            "next_action": next_action,
            "halt": False,
            "reason": doc.get("reason") or f"selected → {next_action}",
        }
    if status == "no_ticket":
        return {
            "next_action": "stop",
            "halt": True,
            "reason": doc.get("reason") or "no_ticket",
        }
    return {
        "next_action": "stop",
        "halt": True,
        "reason": doc.get("reason") or f"select status={status}",
    }


def route_build(doc: dict) -> dict:
    status = doc.get("status")
    if status == "built":
        return {"next_action": "verify", "halt": False, "reason": "built → verify"}
    return {
        "next_action": "stop",
        "halt": True,
        "reason": doc.get("summary") or f"build status={status}",
        "blockers": doc.get("blockers") or [],
    }


def route_verify(doc: dict) -> dict:
    status = doc.get("status")
    if status == "pass":
        return {
            "next_action": "review",
            "halt": False,
            "reason": "verify pass → review",
        }
    return {
        "next_action": "stop",
        "halt": True,
        "reason": "; ".join(doc.get("issues") or []) or f"verify status={status}",
    }


def route_review(doc: dict, *, wants_thorough: bool | None = None) -> dict:
    status = doc.get("status")
    if status is None and wants_thorough is False:
        return {
            "next_action": "mark_done",
            "halt": False,
            "reason": "thorough not required → skipped review",
            "synthesized": {
                "status": "skipped",
                "thorough_review": "never",
                "findings": [],
                "summary": "skipped: wants_thorough is false",
                "next_action": "mark_done",
            },
        }
    if status in ("approved", "skipped"):
        return {
            "next_action": "mark_done",
            "halt": False,
            "reason": f"review {status} → mark_done",
        }
    if status == "request_changes":
        return {
            "next_action": "fix",
            "halt": True,
            "reason": doc.get("summary") or "review request_changes",
        }
    return {
        "next_action": "stop",
        "halt": True,
        "reason": doc.get("summary") or f"review status={status}",
    }


def route_mark_done(
    doc: dict | None,
    *,
    mark_done_mode: str,
    verify_status: str,
    review_status: str,
) -> dict:
    """Decide whether to run tickets.py mark done."""
    if verify_status != "pass":
        return {
            "next_action": "stop",
            "halt": True,
            "reason": f"cannot mark done: verify_status={verify_status}",
            "mark": False,
            "result_status": "blocked",
        }
    if review_status not in ("approved", "skipped"):
        return {
            "next_action": "stop",
            "halt": True,
            "reason": f"cannot mark done: review_status={review_status}",
            "mark": False,
            "result_status": "blocked",
        }
    mode = mark_done_mode.strip().lower()
    if mode == "never":
        return {
            "next_action": "checkpoint",
            "halt": False,
            "reason": "mark_done=never; leave plan at built",
            "mark": False,
            "result_status": "left_built",
        }
    if mode == "auto":
        return {
            "next_action": "mark",
            "halt": False,
            "reason": "mark_done=auto; run tickets.py mark done",
            "mark": True,
            "result_status": "done",
        }
    return {
        "next_action": "stop",
        "halt": True,
        "reason": f"invalid mark_done mode: {mark_done_mode}",
        "mark": False,
        "result_status": "failed",
    }


def route_after_mark(doc: dict) -> dict:
    status = doc.get("status")
    next_action = doc.get("next_action")
    if status in ("done", "left_built") and next_action in (
        "continue_loop",
        "checkpoint",
        "stop",
    ):
        return {
            "next_action": next_action,
            "halt": next_action == "stop",
            "reason": doc.get("reason") or status,
        }
    if status in ("done", "left_built"):
        return {
            "next_action": "checkpoint",
            "halt": False,
            "reason": doc.get("reason") or status,
        }
    return {
        "next_action": "stop",
        "halt": True,
        "reason": doc.get("reason") or f"mark_done status={status}",
    }


ROUTERS = {
    "select": lambda doc, **_: route_select(doc),
    "build": lambda doc, **_: route_build(doc),
    "verify": lambda doc, **_: route_verify(doc),
    "review": lambda doc, **kw: route_review(
        doc, wants_thorough=kw.get("wants_thorough")
    ),
    "mark_done_gate": lambda doc, **kw: route_mark_done(
        doc,
        mark_done_mode=kw["mark_done_mode"],
        verify_status=kw["verify_status"],
        review_status=kw["review_status"],
    ),
    "mark_done": lambda doc, **_: route_after_mark(doc),
}


def _emit(obj: dict, code: int = 0) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def _load_optional(path: Path | None) -> dict | None:
    if path is None:
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object")
    return data


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(add_help=True)
    p.add_argument(
        "--step",
        required=True,
        choices=sorted(ROUTERS),
    )
    p.add_argument("--status-json", type=Path, help="Path to step result JSON")
    p.add_argument(
        "--status-inline",
        help="Inline step result JSON (alternative to --status-json)",
    )
    p.add_argument("--mark-done-mode", default="never")
    p.add_argument("--verify-status", default="")
    p.add_argument("--review-status", default="")
    p.add_argument(
        "--wants-thorough",
        choices=("true", "false"),
        help="For --step review without a prior review JSON: synthesize skipped when false",
    )
    args = p.parse_args(argv)
    try:
        if args.status_inline:
            doc = json.loads(args.status_inline)
            if not isinstance(doc, dict):
                raise ValueError("status JSON root must be an object")
        else:
            doc = _load_optional(args.status_json)
            if doc is None and args.step not in ("review", "mark_done_gate"):
                raise ValueError("--status-json or --status-inline required")
            if doc is None:
                doc = {}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as e:
        _emit(
            {"next_action": "stop", "halt": True, "reason": str(e), "error": str(e)}, 1
        )

    wants: bool | None = None
    if args.wants_thorough is not None:
        wants = args.wants_thorough == "true"

    result = ROUTERS[args.step](
        doc,
        mark_done_mode=args.mark_done_mode,
        verify_status=args.verify_status,
        review_status=args.review_status,
        wants_thorough=wants,
    )
    _emit(result)


if __name__ == "__main__":
    main()
