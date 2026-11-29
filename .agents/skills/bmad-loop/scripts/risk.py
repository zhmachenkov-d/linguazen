# /// script
# requires-python = ">=3.11"
# ///
"""Extract risk from tickets.py find JSON or a plan frontmatter file.

Prints ONLY JSON to stdout.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

_FM_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)


def parse_frontmatter(text: str) -> dict[str, str]:
    """Minimal frontmatter reader: top-level `key: value` scalars only."""
    m = _FM_RE.match(text)
    if not m:
        return {}
    out: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, _, raw = line.partition(":")
        key = key.strip()
        if not key or key.startswith(" ") or key.startswith("\t"):
            continue
        val = raw.strip()
        if (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            val = val[1:-1]
        out[key] = val
    return out


def risk_from_find(doc: dict) -> str:
    risk = doc.get("risk", "")
    return risk if isinstance(risk, str) else ""


def risk_from_plan(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig")
    fm = parse_frontmatter(text)
    return fm.get("risk", "")


def _emit(obj: dict, code: int = 0) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def _load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object")
    return data


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(add_help=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--from-find", type=Path, help="Path to tickets.py find JSON")
    g.add_argument("--from-plan", type=Path, help="Path to plan markdown with frontmatter")
    g.add_argument(
        "--find-json",
        help="Inline find JSON string (alternative to --from-find)",
    )
    args = p.parse_args(argv)
    try:
        if args.from_find is not None:
            doc = _load_json(args.from_find)
            risk = risk_from_find(doc)
            source = "find"
        elif args.find_json is not None:
            doc = json.loads(args.find_json)
            if not isinstance(doc, dict):
                raise ValueError("find JSON root must be an object")
            risk = risk_from_find(doc)
            source = "find"
        else:
            path = args.from_plan
            if not path.is_file():
                _emit({"error": f"plan not found: {path}", "risk": ""}, 1)
            risk = risk_from_plan(path)
            source = "plan"
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as e:
        _emit({"error": str(e), "risk": ""}, 1)
    _emit({"risk": risk, "source": source})


if __name__ == "__main__":
    main()
