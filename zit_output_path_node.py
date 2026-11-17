"""
Node    : ZITOutputPathNode
Package : ComfyUI-Vespera-ZIT (v2.0 Core)
Purpose : Single user-controlled output path router for both SaveImage
          (relative ComfyUI filename_prefix subfolder) and ZITBiometricCullingGateNode
          (absolute or relative target directory). Removes hardcoded output paths
          from downstream custom nodes.
"""

from pathlib import Path

try:
    import folder_paths
except ModuleNotFoundError:
    folder_paths = None


class ZITOutputPathNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "output_path": ("STRING", {"default": "", "multiline": False}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("output_dir", "output_subfolder")
    FUNCTION = "resolve_output_path"
    CATEGORY = "Vespera Dataset Suite/v2 Core"

    def resolve_output_path(self, output_path: str = ""):
        raw = (output_path or "").strip()
        base_out = None
        if folder_paths and folder_paths.get_output_directory():
            base_out = Path(folder_paths.get_output_directory()).resolve()

        if not raw:
            resolved_dir = str(base_out) if base_out else str((Path.cwd() / "output").resolve())
            return (resolved_dir, "")

        cand = Path(raw)
        if cand.is_absolute():
            resolved_dir = str(cand)
            sub = ""
            if base_out:
                try:
                    rel = cand.resolve().relative_to(base_out)
                    sub = "" if str(rel) == "." else rel.as_posix()
                except ValueError:
                    # SaveImage only permits relative prefixes inside ComfyUI's output folder
                    sub = cand.name
            else:
                sub = cand.name
            return (resolved_dir, sub)

        sub = raw.strip("/\\").replace("\\", "/")
        resolved_dir = str(base_out / sub) if base_out else str((Path.cwd() / "output" / sub).resolve())
        return (resolved_dir, sub)
