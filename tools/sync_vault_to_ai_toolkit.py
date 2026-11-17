import sqlite3
import shutil
from pathlib import Path

vault_base = Path(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive")
workspace_base = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")
export_base = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1")

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

# Get captions from slot_locks and golden_champions
cur.execute("SELECT filename, training_caption FROM slot_locks WHERE training_caption IS NOT NULL AND training_caption != ''")
captions_map = {row[0]: row[1] for row in cur.fetchall()}

cur.execute("SELECT filename, training_caption FROM golden_champions WHERE training_caption IS NOT NULL AND training_caption != ''")
for row in cur.fetchall():
    if row[0] not in captions_map:
        captions_map[row[0]] = row[1]

print(f"Total known captions in DB: {len(captions_map)}")

synced_images = 0
synced_captions = 0

for tier in ["T1", "T2", "T3", "T4", "T5"]:
    t_vault = vault_base / tier
    t_export = export_base / tier
    t_export.mkdir(parents=True, exist_ok=True)

    if not t_vault.exists():
        continue

    for img_path in t_vault.glob("*.png"):
        fname = img_path.name
        stem = img_path.stem
        dst_img = t_export / fname
        dst_txt = t_export / f"{stem}.txt"

        # Copy image if missing
        if not dst_img.exists():
            shutil.copy2(img_path, dst_img)
            synced_images += 1

        # Check caption
        if not dst_txt.exists():
            # Check if txt exists in workspace
            src_txt = workspace_base / f"{stem}.txt"
            if src_txt.exists():
                shutil.copy2(src_txt, dst_txt)
                synced_captions += 1
            elif fname in captions_map:
                dst_txt.write_text(captions_map[fname], encoding="utf-8")
                synced_captions += 1
            else:
                # Fallback clean caption
                fallback = f"vespera, {tier.lower()}, authentic unblemished skin, natural mediterranean spiral curls, high fidelity"
                dst_txt.write_text(fallback, encoding="utf-8")
                synced_captions += 1

print(f"Sync complete! Newly copied images: {synced_images}, Newly generated/copied captions: {synced_captions}")

for tier in ["T1", "T2", "T3", "T4", "T5"]:
    t_export = export_base / tier
    imgs = list(t_export.glob("*.png"))
    txts = list(t_export.glob("*.txt"))
    print(f"  {tier}: {len(imgs)} images, {len(txts)} captions")

conn.close()
