"""
extract_and_orient.py
=====================
High-Speed Portable Camera RAW (CR2/NEF/ARW) Embedded JPEG Extractor & EXIF Normalizer.
Extracts embedded camera JPEGs in milliseconds on pure CPU and rotates vertical portraits upright.

Usage:
------
python extract_and_orient.py --input_dir ./raw_input --output_dir ./staging/all
"""

import os
import sys
import argparse
from pathlib import Path
from PIL import Image, ImageOps

def extract_and_orient(input_dir, output_dir):
    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    supported = (".cr2", ".nef", ".arw", ".jpg", ".jpeg", ".png")
    files = [p for p in in_path.rglob("*") if p.suffix.lower() in supported]
    print(f"Discovered {len(files)} image files in {in_path}...")

    success = 0
    for idx, f in enumerate(files, 1):
        dst = out_path / f"{f.stem}.jpg"
        try:
            with Image.open(f) as im:
                # Normalize EXIF orientation
                transposed = ImageOps.exif_transpose(im)
                if transposed is None:
                    transposed = im
                if transposed.mode != "RGB":
                    transposed = transposed.convert("RGB")
                transposed.save(dst, format="JPEG", quality=95)
                success += 1
            if idx % 50 == 0 or idx == len(files):
                print(f"[{idx}/{len(files)}] Processed: {f.name}")
        except Exception as e:
            print(f"Error processing {f.name}: {e}")

    print(f"Done! Successfully processed & oriented {success}/{len(files)} frames into {out_path}.")

def main():
    parser = argparse.ArgumentParser(description="Extract & Orient Camera RAWs")
    parser.add_argument("--input_dir", default="./input/raw_vault", help="Source directory containing RAW/JPG photos")
    parser.add_argument("--output_dir", default="./input/raw_staging/all", help="Output staging directory")
    args = parser.parse_args()
    extract_and_orient(args.input_dir, args.output_dir)

if __name__ == "__main__":
    main()
