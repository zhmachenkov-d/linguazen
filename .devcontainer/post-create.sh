#!/usr/bin/env bash
set -euo pipefail

echo "==> Dev container post-create"

# Safety net if initializeCommand was skipped (e.g. non-Dev-Containers workflows).
bash "$(dirname "${BASH_SOURCE[0]}")/ensure-env.sh"

# Tokenade: compacts tool output for Claude Code (hooks in .claude/settings.json).
# Per-project only; statusline off so nothing is written outside the repo config.
echo "==> Installing Tokenade"
npm install -g --allow-scripts=@tokenade/cli @tokenade/cli
# tokenade detects Claude Code via ~/.claude, which the VS Code extension only
# creates after postCreate runs; pre-create it so detection succeeds.
mkdir -p "$HOME/.claude"
(cd "$(dirname "${BASH_SOURCE[0]}")/.." \
  && TOKENADE_NO_STATUSLINE=1 tokenade install --per-project --only cursor)

# Cursor requires hooks.json "version": 1; tokenade install currently omits it.
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 - "$REPO_ROOT" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
for path in (Path.home() / ".cursor/hooks.json", root / ".cursor/hooks.json"):
    if not path.is_file():
        continue
    data = json.loads(path.read_text())
    if data.get("version") != 1:
        data = {"version": 1, **{k: v for k, v in data.items() if k != "version"}}
        path.write_text(json.dumps(data, indent=2) + "\n")
        print(f"==> Patched {path} with version: 1")
PY

echo "==> Dev container ready"