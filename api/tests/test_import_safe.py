import os
import subprocess
import sys
from pathlib import Path

_API_ROOT = Path(__file__).resolve().parents[1]


def test_import_main_without_db_env() -> None:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("DATABASE_URL", "SESSION_SECRET")
    }
    result = subprocess.run(
        [sys.executable, "-c", "import app.main"],
        cwd=_API_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr