"""
Module  : caption_phase2_golden_joycaption.py
Package : ComfyUI-Vespera-ZIT
Purpose : Automated Headless Batch JoyCaption Alpha Two Runner for Phase 2 Curated Golden Dataset.
          Idempotent & resume-capable; enforces Phase 1 negative biometric dissociation constraints.
"""

import os
import sys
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

# Configuration matching Phase 1 gold standard
TARGET_DIR = Path(r"D:\AI\Projects\ComfyUI\output\phase2_curated_golden")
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

def sanitize_raw_caption(raw_text: str) -> str:
    cleaned = raw_text.strip()
    # Strip any accidental trigger repetitions or robotic prefixes
    import re
    cleaned = re.sub(r'^(?:[Aa]\s+)?(?:photograph|photo|close-up(?:\s+portrait)?|portrait|full-body\s+shot|medium\s+shot)?\s+of\s+(?:vespera|a\s+woman)[,\s]*', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'^(?:the\s+subject\s+is|the\s+woman\s+is)\s+', '', cleaned, flags=re.IGNORECASE)
    return cleaned.strip()

def main():
    start_time = time.time()
    print("=" * 70)
    print("🚀 VESPERA PHASE 2 BATCH JOYCAPTION RUNNER (PHASE 1 PARITY)")
    print(f"Target Directory : {TARGET_DIR}")
    print(f"Model ID         : {MODEL_ID}")
    print(f"Trigger Prefix   : '{TRIGGER_PREFIX}'")
    print("=" * 70)

    if not TARGET_DIR.exists():
        print(f"[!] Error: Target directory does not exist: {TARGET_DIR}")
        sys.exit(1)

    all_images = sorted(list(TARGET_DIR.glob("*.png")))
    total_images = len(all_images)
    print(f"Found {total_images} total golden images in directory.")

    pending_images = [img for img in all_images if not img.with_suffix(".txt").exists()]
    print(f"Images awaiting captioning: {len(pending_images)} (Skipping {total_images - len(pending_images)} already captioned).\n")

    if not pending_images:
        print("[+] All images are already captioned! Nothing to do.")
        return

    print("[*] Initializing 4-bit NF4 JoyCaption model on CUDA...")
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
    print("[+] Model loaded successfully into VRAM.\n")

    convo = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_PROMPT},
    ]
    convo_string = processor.apply_chat_template(convo, tokenize=False, add_generation_prompt=True)

    success_count = 0
    error_count = 0

    for idx, img_path in enumerate(pending_images, 1):
        t0 = time.time()
        txt_path = img_path.with_suffix(".txt")

        try:
            image = Image.open(img_path).convert("RGB")
            inputs = processor(
                text=[convo_string],
                images=[image],
                return_tensors="pt"
            ).to("cuda")
            inputs["pixel_values"] = inputs["pixel_values"].to(torch.bfloat16)

            with torch.inference_mode():
                output_ids = model.generate(
                    **inputs,
                    max_new_tokens=120,
                    do_sample=False  # Greedy decoding for rock-solid factual parity
                )

            input_token_len = inputs.input_ids.shape[1]
            generated_ids = output_ids[0][input_token_len:]
            caption = processor.tokenizer.decode(
                generated_ids,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=False
            ).strip()

            refined_caption = sanitize_raw_caption(caption)
            final_text = f"{TRIGGER_PREFIX}{refined_caption}"

            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(final_text)

            dt = time.time() - t0
            success_count += 1
            if idx % 10 == 0 or idx == 1:
                print(f"[{idx}/{len(pending_images)}] ({idx/len(pending_images)*100:.1f}%) Captioned: {img_path.name} ({dt:.2f}s)")

        except Exception as e:
            error_count += 1
            print(f"[!] Error processing {img_path.name}: {e}")

    total_time = time.time() - start_time
    print("\n" + "=" * 70)
    print(f"🎉 JoyCaption Batch Run Finished in {total_time/60:.2f} minutes.")
    print(f"Successfully Captioned : {success_count} files")
    print(f"Errors                 : {error_count} files")
    print("=" * 70)

if __name__ == "__main__":
    main()
