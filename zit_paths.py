"""
File    : zit_paths.py
Purpose : Cross-platform portable path & endpoint resolver for ComfyUI-ZIT-Dataset-Workstation.

Priority order for ComfyUI paths:
1. Explicit environment variable or `.env` override (`ZIT_COMFY_ROOT`, `ZIT_COMFY_OUTPUT_DIR`, etc.)
2. Active ComfyUI `folder_paths` runtime (for output directory when running inside ComfyUI)
3. Auto-detection when installed under `<ComfyUI>/custom_nodes/<repo>`
4. Sibling `<parent>/ComfyUI` directory if present
5. Portable local fallback (`<REPO_ROOT>/comfyui_local`)
"""

from __future__ import annotations

from pathlib import Path

try:
    from .zit_content_packs import REPO_ROOT, get_env_flag
except ImportError:
    from zit_content_packs import REPO_ROOT, get_env_flag

try:
    import folder_paths  # type: ignore[import-not-found]
except ModuleNotFoundError:
    folder_paths = None


def _resolve_path_env(env_name: str, default: Path) -> Path:
    """Resolve an optional path override from env/`.env`, expanding `~` and relative paths."""
    raw = get_env_flag(env_name, "").strip()
    if not raw:
        return default
    cand = Path(raw).expanduser()
    return cand if cand.is_absolute() else (REPO_ROOT / cand)


def get_comfy_root() -> Path:
    """Return the ComfyUI installation root directory."""
    override = get_env_flag("ZIT_COMFY_ROOT", "").strip()
    if override:
        cand = Path(override).expanduser()
        return cand if cand.is_absolute() else (REPO_ROOT / cand)

    if REPO_ROOT.parent.name == "custom_nodes" or (REPO_ROOT.parent.parent / "main.py").is_file():
        return REPO_ROOT.parent.parent

    sibling = REPO_ROOT.parent / "ComfyUI"
    if sibling.is_dir():
        return sibling

    return REPO_ROOT / "comfyui_local"


def get_comfy_output_dir() -> Path:
    """Return the ComfyUI output root directory."""
    override = get_env_flag("ZIT_COMFY_OUTPUT_DIR", "").strip()
    if override:
        cand = Path(override).expanduser()
        return cand if cand.is_absolute() else (REPO_ROOT / cand)

    if folder_paths is not None:
        try:
            out_dir = folder_paths.get_output_directory()
            if out_dir:
                return Path(out_dir)
        except Exception:
            pass

    return get_comfy_root() / "output"


def get_comfy_loras_dir() -> Path:
    """Return the ComfyUI LoRA models directory."""
    return _resolve_path_env("ZIT_COMFY_LORAS_DIR", get_comfy_root() / "models" / "loras")


def get_comfy_custom_nodes_dir() -> Path:
    """Return the target ComfyUI custom_nodes plugin directory."""
    return _resolve_path_env(
        "ZIT_COMFY_CUSTOM_NODES_DIR",
        get_comfy_root() / "custom_nodes" / "ComfyUI-Vespera-ZIT",
    )


def get_comfy_workflows_dir() -> Path:
    """Return the ComfyUI user workflows directory."""
    return _resolve_path_env(
        "ZIT_COMFY_WORKFLOWS_DIR",
        get_comfy_root() / "user" / "default" / "workflows",
    )


def get_workspace_dir() -> Path:
    """Return the active Curation Studio render workspace directory."""
    return _resolve_path_env("ZIT_WORKSPACE_DIR", get_comfy_output_dir() / "ZIT_450_Sweeps")


def get_logs_dir() -> Path:
    """Return the workstation logs / CSV telemetry directory."""
    return _resolve_path_env("ZIT_LOGS_DIR", REPO_ROOT / "logs")


def get_comfy_url() -> str:
    """Return the ComfyUI HTTP API base URL."""
    val = get_env_flag("ZIT_COMFY_URL", "http://127.0.0.1:8188").strip()
    return val.rstrip("/") or "http://127.0.0.1:8188"


def get_ollama_url() -> str:
    """Return the Ollama HTTP API base URL."""
    val = get_env_flag("ZIT_OLLAMA_URL", "http://127.0.0.1:11434").strip()
    return val.rstrip("/") or "http://127.0.0.1:11434"
