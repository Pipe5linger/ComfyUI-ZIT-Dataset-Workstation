"""
Root Launcher for ZIT Dataset Balance & Curation Studio (`:8886`).
Run directly with:
    python run_studio.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import uvicorn

REPO_ROOT = Path(__file__).resolve().parent
CURATION_DIR = REPO_ROOT / "tools" / "curation"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(CURATION_DIR) not in sys.path:
    sys.path.insert(0, str(CURATION_DIR))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Launch ZIT Dataset Balance & Curation Studio WebUI."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8886, help="Bind port (default: 8886)")
    args = parser.parse_args(argv)

    import dataset_450_webui  # noqa: E402

    print(f"Launching ZIT Dataset Balance & Curation Studio at http://{args.host}:{args.port}")
    uvicorn.run(dataset_450_webui.app, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
