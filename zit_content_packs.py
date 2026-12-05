"""
File    : zit_content_packs.py
Purpose : Optional Content Pack & Feature Flag Loader for ComfyUI-ZIT-Dataset-Workstation.

Enforces an SFW-by-default core while allowing users to drop in optional adult/boudoir
content packs under `data/packs/adult/` and enable them via `ZIT_ENABLE_ADULT_PACK=1`
in the environment or local `.env` file.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent

_DOTENV_CACHE: dict[str, str] | None = None
_JSON_CACHE: dict[str, Any] = {}
_TRUTHY_VALUES = {"1", "true", "yes", "on"}


def _parse_dotenv(env_path: Path) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file without external dependencies."""
    parsed: dict[str, str] = {}
    if not env_path.is_file():
        return parsed

    try:
        raw_text = env_path.read_text(encoding="utf-8")
    except OSError:
        return parsed

    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[7:].strip()
        if not key:
            continue

        val = val.strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            if len(val) >= 2:
                val = val[1:-1]
        elif " #" in val:
            val = val.split(" #", 1)[0].strip()

        parsed[key] = val

    return parsed


def _get_dotenv_values() -> dict[str, str]:
    global _DOTENV_CACHE
    if _DOTENV_CACHE is None:
        _DOTENV_CACHE = _parse_dotenv(REPO_ROOT / ".env")
    return _DOTENV_CACHE


def reload_pack_cache() -> None:
    """Clear cached .env values and adult pack JSON payloads."""
    global _DOTENV_CACHE
    _DOTENV_CACHE = None
    _JSON_CACHE.clear()


def get_env_flag(name: str, default: str = "") -> str:
    """Read flag from process environment first, then `<REPO_ROOT>/.env`."""
    if name in os.environ:
        return os.environ[name]
    dotenv_vals = _get_dotenv_values()
    if name in dotenv_vals:
        return dotenv_vals[name]
    return default


def get_adult_pack_dir() -> Path:
    """Return the configured adult content pack directory."""
    override = get_env_flag("ZIT_ADULT_PACK_DIR", "").strip()
    if override:
        p = Path(override)
        return p if p.is_absolute() else (REPO_ROOT / p)
    return REPO_ROOT / "data" / "packs" / "adult"


def is_adult_pack_enabled() -> bool:
    """Return True only when ZIT_ENABLE_ADULT_PACK is truthy and the pack dir exists."""
    flag = get_env_flag("ZIT_ENABLE_ADULT_PACK", "0").strip().lower()
    if flag not in _TRUTHY_VALUES:
        return False
    return get_adult_pack_dir().is_dir()


def load_adult_pack_json(filename: str, default: Any = None) -> Any:
    """Load and cache JSON from `get_adult_pack_dir() / filename` if enabled."""
    if not is_adult_pack_enabled():
        return default

    pack_dir = get_adult_pack_dir()
    target = pack_dir / filename
    cache_key = str(target.resolve()) if target.exists() else str(target)
    if cache_key in _JSON_CACHE:
        return _JSON_CACHE[cache_key]

    if not target.is_file():
        return default

    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        _JSON_CACHE[cache_key] = data
        return data
    except Exception as exc:
        print(f"[ZITContentPacks] Warning: Failed reading {target}: {exc}")
        return default


def get_adult_pack_status() -> dict[str, Any]:
    """Return a status summary dictionary for diagnostics and UI/CLI reporting."""
    env_flag = get_env_flag("ZIT_ENABLE_ADULT_PACK", "0")
    pack_dir = get_adult_pack_dir()
    pack_installed = pack_dir.is_dir()
    files = sorted(p.name for p in pack_dir.glob("*.json")) if pack_installed else []
    return {
        "enabled": is_adult_pack_enabled(),
        "env_flag": env_flag,
        "pack_dir": str(pack_dir),
        "pack_installed": pack_installed,
        "files": files,
    }
