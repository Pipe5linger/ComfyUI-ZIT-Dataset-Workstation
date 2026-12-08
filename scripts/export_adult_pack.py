"""
File    : scripts/export_adult_pack.py
Purpose : Validate and package the optional Adult/Boudoir/Tier-2 Content Pack
          (`data/packs/adult/`) into a clean drop-in archive for CivitAI / companion release.
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PACK_DIR = REPO_ROOT / "data" / "packs" / "adult"
DEFAULT_OUTPUT_ZIP = REPO_ROOT / "dist" / "ComfyUI-Dataset-Workstation-Adult-Pack-v2.0.0.zip"

INSTALL_INSTRUCTIONS_TXT = """ComfyUI-Dataset-Workstation — Optional Adult Content Pack (v2.0.0)
======================================================================

This optional companion pack restores the Adult / Boudoir / Tier-2 Raw Anatomy
and legacy Tier-5 vaults that are intentionally omitted from the SFW-by-default
public GitHub repository.

Quick Install (3 Steps):
1. Extract this archive directly into your `ComfyUI-Dataset-Workstation`
   root directory so the JSON files live under:
       data/packs/adult/

2. Copy `.env.example` to `.env` in your repository root (if you have not already)
   and set:
       ZIT_ENABLE_ADULT_PACK=1

3. Restart ComfyUI (or your Curation Studio server).
   To disable adult pools again at any time, set `ZIT_ENABLE_ADULT_PACK=0`
   in `.env` without deleting the files.
"""


def validate_pack(pack_dir: Path) -> tuple[dict, list[Path]]:
    """Validate manifest.json and every referenced JSON file inside pack_dir."""
    if not pack_dir.is_dir():
        raise FileNotFoundError(f"Adult pack directory not found: {pack_dir}")

    manifest_path = pack_dir / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing manifest.json in {pack_dir}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("manifest.json must be a JSON object")

    files_map = manifest.get("files")
    if not isinstance(files_map, dict) or not files_map:
        raise ValueError("manifest.json 'files' mapping is missing or empty")

    validated_paths: list[Path] = [manifest_path]
    for filename in sorted(files_map.keys()):
        target = pack_dir / filename
        if not target.is_file():
            raise FileNotFoundError(f"Manifest lists missing file: {target}")
        payload = json.loads(target.read_text(encoding="utf-8"))
        if not payload:
            raise ValueError(f"Pack file is empty: {target}")
        validated_paths.append(target)

    return manifest, validated_paths


def build_pack_zip(pack_dir: Path, output_zip: Path) -> tuple[Path, int]:
    """Bundle validated pack files + INSTALL_ADULT_PACK.txt into output_zip."""
    _, files = validate_pack(pack_dir)
    output_zip.parent.mkdir(parents=True, exist_ok=True)

    rel_prefix = Path("data") / "packs" / "adult"
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("INSTALL_ADULT_PACK.txt", INSTALL_INSTRUCTIONS_TXT.encode("utf-8"))
        for file_path in files:
            arcname = (rel_prefix / file_path.name).as_posix()
            zf.write(file_path, arcname=arcname)

    return output_zip, len(files) + 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate and export the optional ComfyUI Dataset Workstation Adult Content Pack."
    )
    parser.add_argument(
        "--pack-dir",
        type=Path,
        default=DEFAULT_PACK_DIR,
        help="Path to adult pack directory (default: data/packs/adult)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_ZIP,
        help="Output zip path (default: dist/ComfyUI-Dataset-Workstation-Adult-Pack-v2.0.0.zip)",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Validate manifest and JSON files only without writing a zip archive.",
    )
    args = parser.parse_args(argv)

    try:
        manifest, files = validate_pack(args.pack_dir)
        if args.verify:
            print(
                f"OK: Verified pack '{manifest.get('pack_id')}' v{manifest.get('version')} "
                f"({len(files)} JSON files including manifest.json)"
            )
            return 0

        out_path, count = build_pack_zip(args.pack_dir, args.output)
        size_kb = out_path.stat().st_size / 1024.0
        print(f"OK: Built {out_path} ({count} archive entries, {size_kb:.1f} KB)")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
