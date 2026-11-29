# /// script
# requires-python = ">=3.11"
# ///
"""Select the next ticket from tickets.py next (+ optional status) JSON.

Prints ONLY JSON to stdout matching the select-step contract.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _refs(rows: list[Any]) -> list[str]:
    out: list[str] = []
    for row in rows:
        if isinstance(row, dict) and row.get("ref") is not None:
            out.append(str(row["ref"]))
    return out


def _backlog_excluded(next_doc: dict) -> list[str]:
    backlog = next_doc.get("backlog")
    if not isinstance(backlog, dict):
        return []
    seen: list[str] = []
    for group in ("ready_to_refine", "ready_to_start", "in_progress", "blocked", "tickets"):
        rows = backlog.get(group, [])
        if not isinstance(rows, list):
            continue
        for ref in _refs(rows):
            if ref not in seen:
                seen.append(ref)
    return seen


def _index_by_ref(rows: list[Any]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for row in rows:
        if isinstance(row, dict) and row.get("ref") is not None:
            out[str(row["ref"])] = row
    return out


def _ordered_candidates(next_doc: dict, status_doc: dict | None) -> list[tuple[str, dict]]:
    """Candidates from ready_to_refine / ready_to_start, never backlog.

    When status is provided, walk status tickets in build order and keep those
    that appear in either ready group. Otherwise: refine group first, then start
    (board: refine before build when both exist and no status order).
    """
    refine = next_doc.get("ready_to_refine") or []
    start = next_doc.get("ready_to_start") or []
    if not isinstance(refine, list):
        refine = []
    if not isinstance(start, list):
        start = []
    refine_map = _index_by_ref(refine)
    start_map = _index_by_ref(start)
    ready_refs = set(refine_map) | set(start_map)

    if status_doc and isinstance(status_doc.get("tickets"), list):
        ordered: list[tuple[str, dict]] = []
        for row in status_doc["tickets"]:
            if not isinstance(row, dict) or row.get("ref") is None:
                continue
            ref = str(row["ref"])
            if ref not in ready_refs:
                continue
            if ref in refine_map:
                ordered.append(("refine", refine_map[ref]))
            else:
                ordered.append(("build", start_map[ref]))
        if ordered:
            return ordered

    out: list[tuple[str, dict]] = [("refine", r) for r in refine if isinstance(r, dict) and r.get("ref")]
    out.extend(("build", r) for r in start if isinstance(r, dict) and r.get("ref"))
    return out


def select_ticket(next_doc: dict, status_doc: dict | None = None) -> dict:
    excluded = _backlog_excluded(next_doc)
    problems = next_doc.get("problems")
    if isinstance(problems, list) and problems:
        return {
            "status": "blocked",
            "ticket_ref": None,
            "ticket_status": None,
            "reason": "tickets.py next reported problems",
            "excluded_backlog": excluded,
            "next_action": "stop",
            "questions": [str(p) for p in problems],
        }

    candidates = _ordered_candidates(next_doc, status_doc)
    if not candidates:
        return {
            "status": "no_ticket",
            "ticket_ref": None,
            "ticket_status": None,
            "reason": "no ready_to_start or ready_to_refine candidates",
            "excluded_backlog": excluded,
            "next_action": "stop",
            "questions": [],
        }

    action, row = candidates[0]
    ref = str(row["ref"])
    ticket_status = str(row.get("status") or row.get("state") or "")
    if action == "refine":
        reason = f"first candidate {ref} needs refine (ready_to_refine)"
        next_action = "refine"
    else:
        reason = f"first candidate {ref} is ready_to_start"
        next_action = "build"
    return {
        "status": "selected",
        "ticket_ref": ref,
        "ticket_status": ticket_status,
        "reason": reason,
        "excluded_backlog": excluded,
        "next_action": next_action,
        "questions": [],
        "plan_checkpoint": bool(row.get("plan_checkpoint")),
        "done_checkpoint": bool(row.get("done_checkpoint")),
        "hitl": bool(row.get("hitl")),
        "risk": str(row.get("risk") or ""),
    }


def _load(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: JSON root must be an object")
    return data


def _emit(obj: dict, code: int = 0) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(add_help=True)
    p.add_argument("--next", type=Path, required=True, help="Path to tickets.py next JSON")
    p.add_argument("--status", type=Path, help="Optional path to tickets.py status JSON")
    args = p.parse_args(argv)
    try:
        next_doc = _load(args.next)
        status_doc = _load(args.status) if args.status else None
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as e:
        _emit(
            {
                "status": "blocked",
                "ticket_ref": None,
                "ticket_status": None,
                "reason": str(e),
                "excluded_backlog": [],
                "next_action": "stop",
                "questions": [str(e)],
            },
            1,
        )
    _emit(select_ticket(next_doc, status_doc))


if __name__ == "__main__":
    main()
