"""
scripts/sync_to_comfy.py
========================
Automated Safe Synchronization Engine for Vespera ZIT Suite.
Strictly obeys the Project Taboo Rule: ZERO HARDLINKS EVER.
Performs clean shutil.copy2 mirror copies from the Git Workspace
to ComfyUI custom_nodes and user workflows directory.
"""

import os
import sys
import shutil
from pathlib import Path

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

SRC_ROOT = Path(__file__).resolve().parent.parent
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from zit_paths import get_comfy_custom_nodes_dir, get_comfy_workflows_dir  # noqa: E402

DST_CUSTOM_NODES = get_comfy_custom_nodes_dir()
DST_WORKFLOWS = get_comfy_workflows_dir()

IGNORE_PATTERNS = shutil.ignore_patterns(
    "__pycache__", "*.pyc", ".git*", "*.tmp", "*.bak*", "sweep_rankings.db"
)

def copy_tree_safe(src: Path, dst: Path):
    """Recursively copies files using shutil.copy2, verifying zero hardlinks."""
    dst.mkdir(parents=True, exist_ok=True)
    count = 0
    for root, dirs, files in os.walk(src):
        # Exclude ignored directories
        dirs[:] = [
            d for d in dirs
            if not d.startswith(".") and d not in ["__pycache__", "_archive", "dist", "scratch", "logs"]
        ]
        rel = Path(root).relative_to(src)
        target_dir = dst / rel
        target_dir.mkdir(parents=True, exist_ok=True)

        for f in files:
            if f.endswith((".pyc", ".bak", ".tmp")):
                continue
            s_file = Path(root) / f
            d_file = target_dir / f

            # Copy file (never hardlink)
            shutil.copy2(s_file, d_file)
            
            # Double-check hardlink count
            stat = os.stat(d_file)
            if stat.st_nlink > 1:
                print(f"[!] CRITICAL TABOO WARNING: Multiple hardlinks detected on {d_file}!")
            count += 1
    return count

def sync_workflows_protected(src_dir: Path, dst_dir: Path):
    """
    Bi-directional, canvas-protecting workflow synchronization.
    Strictly enforces AGENTS.md Protocol 7:
    - ComfyUI GUI user directory is the authoritative source for visual canvas layouts.
    - Newer workflows in ComfyUI are reverse-synced back to the Git workspace.
    - Workflows in ComfyUI are NEVER blindly clobbered by older repo files.
    - Safety backups are generated before any forward sync.
    """
    dst_dir.mkdir(parents=True, exist_ok=True)
    synced_forward = 0
    synced_reverse = 0

    # 1. Inspect source repo workflows against destination
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = [
            d for d in dirs
            if not d.startswith(".") and d not in ["__pycache__", "_archive", "dist", "scratch", "logs"]
        ]
        rel = Path(root).relative_to(src_dir)
        target_dir = dst_dir / rel
        target_dir.mkdir(parents=True, exist_ok=True)

        for f in files:
            if not f.endswith(".json"):
                continue
            s_file = Path(root) / f
            d_file = target_dir / f

            if d_file.exists():
                s_mtime = s_file.stat().st_mtime
                d_mtime = d_file.stat().st_mtime

                # ComfyUI version is newer: Bobby adjusted and saved canvas in GUI!
                if d_mtime > s_mtime + 1.0:
                    shutil.copy2(d_file, s_file)
                    print(f"  [🔄 REVERSE-SYNC] ComfyUI canvas layout is newer: {f} -> Updated repo workspace.")
                    synced_reverse += 1
                elif s_mtime > d_mtime + 1.0:
                    # Repo version is newer: create backup first, then forward sync
                    bak_file = target_dir / f"{s_file.stem}.pre_sync.bak"
                    shutil.copy2(d_file, bak_file)
                    shutil.copy2(s_file, d_file)
                    print(f"  [+] Forward-synced updated workflow to ComfyUI (backup saved): {f}")
                    synced_forward += 1
            else:
                shutil.copy2(s_file, d_file)
                print(f"  [+] Synced new workflow to ComfyUI: {f}")
                synced_forward += 1

    return synced_forward, synced_reverse


def main():
    print("=" * 60)
    print("🔄 VESPERA ZIT WORKSPACE -> COMFYUI SAFE SYNC")
    print(f"Source Git Repo : {SRC_ROOT}")
    print(f"Destination Node: {DST_CUSTOM_NODES}")
    print("=" * 60)

    if not SRC_ROOT.exists():
        print(f"[!] Source root does not exist: {SRC_ROOT}")
        sys.exit(1)

    print("[*] Synchronizing custom node codebase & data vaults...")
    node_files_count = copy_tree_safe(SRC_ROOT, DST_CUSTOM_NODES)
    print(f"[+] Synced {node_files_count} files into ComfyUI custom nodes.")

    # Mirror workflows with canvas layout protection
    src_wf = SRC_ROOT / "workflows"
    if src_wf.exists():
        print("[*] Synchronizing workflow JSONs (Canvas Protection Active)...")
        fwd, rev = sync_workflows_protected(src_wf, DST_WORKFLOWS)
        print(f"[+] Workflows processed: {fwd} forward synced, {rev} reverse-synced (canvas layouts preserved).")

    print("\n✅ Synchronization Complete (Zero Hardlinks & Canvas Layouts Guarded).")

if __name__ == "__main__":
    main()
