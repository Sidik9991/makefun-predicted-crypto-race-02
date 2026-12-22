"""Sandbox entrypoint (program/v1, Python 3.13, stdlib only).

Copies PREDICTED.json from the repository root (/bot) to /output.
Never exits non-zero on a content problem: a missing or malformed bind
file shrinks to an empty placeholder instead of failing the run.
Live trading runs outside the sandbox via bot.py.
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        return 0
    src = bot_dir / "PREDICTED.json"
    dst = output_dir / "PREDICTED.json"
    try:
        data = json.loads(src.read_text())
        if not isinstance(data, dict) or "handle" not in data:
            raise ValueError("bind file missing handle")
        shutil.copyfile(src, dst)
    except Exception as exc:  # shrink, never fail
        print(f"PREDICTED.json not copied ({exc}); writing placeholder")
        try:
            dst.write_text(json.dumps({"handle": "", "order": {}, "receipt": {}}))
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
