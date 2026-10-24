"""
post_caption_and_train.py
=========================
Automated Post-Captioning & Training Pipeline for Vespera ZIT LoRA v5.

Workflow:
1. Awaits completion of JoyCaption Alpha Two batch run (603 captions).
2. Sanitizes & verifies caption precision (enforces 'vespera, ' trigger, strips redundant tokens).
3. Stages clean 1:1 image/caption pairs in ai-toolkit dataset directory.
4. Generates master training config (vespera_zit_v5_master.yaml).
5. Kicks off ai-toolkit LoRA training with full GPU acceleration.
"""

import os
import sys
import time
import shutil
import re
import subprocess
from pathlib import Path

# Force UTF-8 on Windows stdout/stderr
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Paths
COMFY_DATASET_DIR = Path(r"D:\AI\Projects\ComfyUI\output\dataset_images")
AI_TOOLKIT_DIR = Path(r"D:\AI\Projects\ai-toolkit")
AI_TOOLKIT_PYTHON = AI_TOOLKIT_DIR / "venv" / "Scripts" / "python.exe"
AI_TOOLKIT_RUN = AI_TOOLKIT_DIR / "run.py"
STAGE_DATASET_DIR = AI_TOOLKIT_DIR / "Ves_Character_Lora_v5_dataset" / "Images"
CONFIG_PATH = AI_TOOLKIT_DIR / "config" / "vespera_zit_v5_master.yaml"
OUTPUT_DIR = AI_TOOLKIT_DIR / "output" / "vespera_zit_v5_master"

TOTAL_EXPECTED = 603

def wait_for_captioning():
    print("=" * 60)
    print("[*] VESPERA POST-CAPTION & TRAIN PIPELINE ACTIVATED")
    print("=" * 60)
    print(f"[*] Monitoring caption generation in: {COMFY_DATASET_DIR}")
    print(f"[*] Target count: {TOTAL_EXPECTED} caption files")
    
    last_count = 0
    stagnant_cycles = 0
    
    while True:
        png_files = list(COMFY_DATASET_DIR.glob("*.png"))
        txt_files = list(COMFY_DATASET_DIR.glob("*.txt"))
        current_count = len(txt_files)
        
        if current_count != last_count:
            pct = current_count * 100 / max(1, len(png_files))
            print(f"[{time.strftime('%H:%M:%S')}] Progress: {current_count}/{len(png_files)} captions generated ({pct:.1f}%)")
            last_count = current_count
            stagnant_cycles = 0
        else:
            stagnant_cycles += 1
            
        if current_count >= TOTAL_EXPECTED and len(png_files) >= TOTAL_EXPECTED:
            print(f"\n[+] JoyCaption pass complete! All {current_count} captions generated.")
            break
            
        # Fallback: if stagnant for 5 minutes and count > 550, check if all PNGs are paired
        if stagnant_cycles >= 15 and current_count >= 500:
            print(f"[!] Warning: Count stagnant at {current_count}. Verifying completion...")
            missing = [p for p in png_files if not p.with_suffix('.txt').exists()]
            if not missing:
                print("[+] All PNGs have matching TXT files. Proceeding.")
                break
                
        time.sleep(20)
        
    print("[*] Cooling down 15s to allow VRAM deallocation and file flushes...")
    time.sleep(15)

def sanitize_captions():
    print("\n" + "=" * 60)
    print("[*] SANITIZING & REFINING CAPTION PRECISION")
    print("=" * 60)
    
    txt_files = sorted(list(COMFY_DATASET_DIR.glob("*.txt")))
    print(f"[*] Inspecting {len(txt_files)} captions for trigger alignment and syntax...")
    
    refined_count = 0
    
    for txt_path in txt_files:
        with open(txt_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            
        original = content
        
        # 1. Clean repetitive JoyCaption phrases
        content = re.sub(
            r'^(vespera,\s*)(?:[Aa]\s+)?(?:photograph|photo|close-up(?:\s+portrait)?|portrait|full-body\s+shot|medium\s+shot)?\s+of\s+vespera,\s*(?:a\s+woman\s+)?',
            r'\1a woman ',
            content,
            flags=re.IGNORECASE
        )
        
        # 2. Fix stuttering double triggers: 'vespera, vespera, ' -> 'vespera, '
        content = re.sub(r'^(vespera,\s*)+', r'vespera, ', content, flags=re.IGNORECASE)
        
        # 3. Ensure starts with 'vespera, '
        if not content.lower().startswith("vespera, "):
            content = "vespera, " + content
            
        # 4. Clean excess whitespace / formatting
        content = re.sub(r'\s+', ' ', content).strip()
        
        if content != original:
            refined_count += 1
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(content)
                
    print(f"[+] Caption sanitization finished: {refined_count}/{len(txt_files)} captions optimized.")
    if txt_files:
        sample = txt_files[0]
        with open(sample, "r", encoding="utf-8") as f:
            print(f"[*] Sample caption ({sample.name}):\n    \"{f.read()[:160]}...\"")

def stage_dataset():
    print("\n" + "=" * 60)
    print("[*] STAGING DATASET FOR AI-TOOLKIT")
    print("=" * 60)
    
    STAGE_DATASET_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[*] Destination directory: {STAGE_DATASET_DIR}")
    
    png_files = sorted(list(COMFY_DATASET_DIR.glob("*.png")))
    copied = 0
    
    for png in png_files:
        txt = png.with_suffix(".txt")
        if not txt.exists():
            print(f"[!] Warning: Missing caption for {png.name}, skipping.")
            continue
            
        dest_png = STAGE_DATASET_DIR / png.name
        dest_txt = STAGE_DATASET_DIR / txt.name
        
        shutil.copy2(png, dest_png)
        shutil.copy2(txt, dest_txt)
        copied += 1
        
    print(f"[+] Successfully staged {copied} paired images and captions in ai-toolkit.")
    
    final_pngs = len(list(STAGE_DATASET_DIR.glob("*.png")))
    final_txts = len(list(STAGE_DATASET_DIR.glob("*.txt")))
    print(f"[*] Verification: {final_pngs} PNGs, {final_txts} TXTs (Total: {final_pngs + final_txts} files).")
    if final_pngs != final_txts:
        raise RuntimeError(f"Mismatch in staged dataset: {final_pngs} PNGs vs {final_txts} TXTs")

def write_training_yaml():
    print("\n" + "=" * 60)
    print("[*] WRITING MASTER TRAINING CONFIG (vespera_zit_v5_master.yaml)")
    print("=" * 60)
    
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    yaml_content = f"""job: extension
config:
  name: vespera_zit_v5_master
  process:
  - type: sd_trainer
    training_folder: {str(OUTPUT_DIR)}
    device: cuda:0
    datasets:
    - folder_path: {str(STAGE_DATASET_DIR)}
      caption_ext: txt
      resolution:
      - 768
      cache_latents_to_disk: true
      cache_text_embeddings: true
    model:
      name_or_path: D:\\AI\\Models\\StableDiffusion\\Z-Image-Base
      arch: zimage
      quantize: true
      qtype: qfloat8
      low_vram: false
    training_adapter: ostris/zimage_turbo_training_adapterV2
    save:
      dtype: bfloat16
      save_every: 250
      max_step_saves_to_keep: 12
    train:
      batch_size: 1
      steps: 3000
      gradient_checkpointing: true
      train_unet: true
      train_text_encoder: false
      lr: 0.0002
      optimizer: adamw8bit
      dtype: bf16
      disable_sampling: true
      max_grad_norm: 1.0
    network:
      type: lora
      rank: 64
      alpha: 64
      transformer_only: false
meta:
  name: vespera_zit_v5_master
  version: 5.0
"""
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        f.write(yaml_content)
        
    print(f"[+] Saved training configuration to:\n    {CONFIG_PATH}")
    print(f"[*] Training targets: 3,000 steps, AdamW-8bit, Rank 64, Alpha 64, Resolution 768px.")

def launch_training():
    print("\n" + "=" * 60)
    print("[*] LAUNCHING AI-TOOLKIT TRAINING")
    print("=" * 60)
    
    cmd = [
        str(AI_TOOLKIT_PYTHON),
        str(AI_TOOLKIT_RUN),
        str(CONFIG_PATH)
    ]
    
    print(f"[*] Command: {' '.join(cmd)}")
    print(f"[*] Working Directory: {AI_TOOLKIT_DIR}")
    print("[*] Starting training process...\n")
    
    sys.stdout.flush()
    
    process = subprocess.Popen(
        cmd,
        cwd=str(AI_TOOLKIT_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        encoding="utf-8",
        errors="replace"
    )
    
    for line in iter(process.stdout.readline, ''):
        print(line, end='', flush=True)
        
    process.stdout.close()
    return_code = process.wait()
    
    if return_code == 0:
        print("\n" + "=" * 60)
        print("[+] TRAINING RUN COMPLETED SUCCESSFULLY!")
        print(f"LoRA checkpoints saved in: {OUTPUT_DIR}")
        print("=" * 60)
    else:
        print(f"\n[!] Training process exited with error code: {return_code}")
        sys.exit(return_code)

if __name__ == "__main__":
    wait_for_captioning()
    sanitize_captions()
    stage_dataset()
    write_training_yaml()
    launch_training()
