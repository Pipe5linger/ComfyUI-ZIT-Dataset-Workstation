"""
scripts/verify_captions_joycaption.py
====================================
Dual-Stage Caption Verification pass for Vespera ZIT v2.0 Pipeline:
1. Reads locked Golden 50 images in D:\\AI\\Projects\\ai-toolkit\\datasets\\vespera_v2_phase1
2. Runs JoyCaption Alpha Two (4-bit NF4) to describe what ACTUALLY rendered (pose, fabrics, setting, lighting)
3. Enforces strict Phase 1 negative biometric dissociation:
   Mathematically strips all invariant facial, ocular, and anatomical traits using data/characters/vespera.json regexes.
4. Prepends the pure trigger word 'vespera, ' and writes back the verified ground-truth .txt caption.
"""

import os
import sys
import re
import json
import time
from pathlib import Path
from PIL import Image

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import torch
from transformers import (
    AutoProcessor,
    LlavaForConditionalGeneration,
    BitsAndBytesConfig
)

DATASET_DIR = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1")
VESPERA_JSON = Path(__file__).resolve().parent.parent / "data" / "characters" / "vespera.json"
TRIGGER_PREFIX = "vespera, "
MODEL_ID = "fancyfeast/llama-joycaption-alpha-two-hf-llava"

SYSTEM_PROMPT = (
    "You are an expert descriptive captioner for image dataset creation. "
    "Write a direct, highly specific description of the image. "
    "Do NOT use conversational filler or sentence starters like 'The subject is', 'The background shows', "
    "or 'The camera angle is'. "
    "Start directly with the subject's pose, stance, and exact clothing materials/fabrics (e.g. velvet, leather, silk, denim). "
    "Describe specific environment details, lighting conditions, wet/dry surfaces, and camera framing. "
    "CRITICAL CONSTRAINT: DO NOT mention, describe, or reference the face, eyes, lips, makeup, skin, "
    "hair, or biological traits. Treat biological features as completely invisible."
)

USER_PROMPT = "Write a concise, descriptive scene caption following the system rules."

def load_strip_regexes():
    if VESPERA_JSON.exists():
        try:
            with open(VESPERA_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("invariant_strip_regex", [])
        except Exception:
            pass
    return [
        r'\bvespera\b', r'\bhazel[- ]green eyes\b', r'\bhigh cheekbones\b',
        r'\bbutton nose\b', r'\bcupid\'?s bow\b', r'\bbeauty mark\b',
        r'\b3[bB]/3[cC] curls\b', r'\bneutral[- ]warm olive\b', r'\bhourglass\b'
    ]

def sanitize_raw_caption(raw_text: str, strip_patterns: list) -> str:
    cleaned = raw_text.strip()
    cleaned = re.sub(r'^(?:[Aa]\s+)?(?:photograph|photo|close-up(?:\s+portrait)?|portrait|full-body\s+shot|medium\s+shot)?\s+of\s+(?:vespera|a\s+woman)[,\s]*', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'^(?:the\s+subject\s+is|the\s+woman\s+is)\s+', '', cleaned, flags=re.IGNORECASE)
    
    for pat in strip_patterns:
        cleaned = re.sub(pat, '', cleaned, flags=re.IGNORECASE)

    cleaned = re.sub(r',\s*,+', ',', cleaned)
    cleaned = re.sub(r'^\s*,\s*', '', cleaned)
    cleaned = re.sub(r'\s*,\s*$', '', cleaned)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned

def main():
    print("=" * 70)
    print("🚀 VESPERA v2.0 DUAL-STAGE JOYCAPTION VERIFICATION RUNNER")
    print(f"Dataset Directory : {DATASET_DIR}")
    print(f"Model ID          : {MODEL_ID}")
    print("=" * 70)

    if not DATASET_DIR.exists():
        print(f"[!] Dataset directory does not exist: {DATASET_DIR}")
        return

    images = sorted(list(DATASET_DIR.glob("*.png")))
    if not images:
        print("[!] No images found in dataset staging.")
        return

    print(f"Found {len(images)} images to verify.")
    strip_regexes = load_strip_regexes()

    print("[*] Loading JoyCaption NF4 model into VRAM...")
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16
    )

    processor = AutoProcessor.from_pretrained(MODEL_ID)
    model = LlavaForConditionalGeneration.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=torch.bfloat16
    )
    model.eval()
    print("[+] Model ready.\n")

    convo = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_PROMPT},
    ]
    convo_string = processor.apply_chat_template(convo, tokenize=False, add_generation_prompt=True)

    for idx, img_p in enumerate(images, 1):
        t0 = time.time()
        txt_p = img_p.with_suffix(".txt")

        # Read existing compiler draft caption if present
        existing_draft = txt_p.read_text(encoding="utf-8") if txt_p.exists() else ""

        try:
            image = Image.open(img_p).convert("RGB")
            inputs = processor(text=[convo_string], images=[image], return_tensors="pt").to("cuda")
            inputs["pixel_values"] = inputs["pixel_values"].to(torch.bfloat16)

            with torch.inference_mode():
                output_ids = model.generate(**inputs, max_new_tokens=120, do_sample=False)

            input_token_len = inputs.input_ids.shape[1]
            generated_ids = output_ids[0][input_token_len:]
            raw_caption = processor.tokenizer.decode(generated_ids, skip_special_tokens=True).strip()

            sanitized_joy = sanitize_raw_caption(raw_caption, strip_regexes)
            final_caption = f"{TRIGGER_PREFIX}{sanitized_joy}"

            txt_p.write_text(final_caption, encoding="utf-8")
            dt = time.time() - t0
            print(f"[{idx:2d}/{len(images)}] Verified: {img_p.name} ({dt:.2f}s)")
        except Exception as e:
            print(f"[!] Error on {img_p.name}: {e}")

    print("\n[+] Dual-Stage Caption Verification Complete!")

if __name__ == "__main__":
    main()

