"""
scripts/run_joycaption_folder.py
================================
Parameterized, resume-capable JoyCaption Alpha Two batch captioner for any
user-specified dataset staging directory.

Uses the exact JoyCaption Alpha Two (4-bit NF4) + negative biometric dissociation
sanitization pipeline from the Vespera ZIT LoRA bakes:
1. Scans --target-dir for *.png images.
2. Skips already-captioned images unless --overwrite is passed.
3. Strips invariant facial/ocular/biological descriptors via data/characters/vespera.json regexes.
4. Prepends trigger prefix (default: "vespera, ") and writes UTF-8 .txt pairs.
"""

import argparse
import json
import re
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

DEFAULT_MODEL_ID = "fancyfeast/llama-joycaption-alpha-two-hf-llava"
DEFAULT_VESPERA_JSON = Path(__file__).resolve().parent.parent / "data" / "characters" / "vespera.json"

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

FALLBACK_STRIP_PATTERNS = [
    r"\bvespera\b",
    r"\bhazel[- ]green eyes\b",
    r"\bhigh cheekbones\b",
    r"\bbutton nose\b",
    r"\bcupid'?s bow\b",
    r"\bbeauty mark\b",
    r"\b3[bB]/3[cC] curls\b",
    r"\bneutral[- ]warm olive\b",
    r"\bhourglass\b",
]


def load_strip_regexes(vespera_json: Path) -> list[str]:
    """Load invariant biometric strip regexes from character JSON if available."""
    if vespera_json.exists():
        try:
            data = json.loads(vespera_json.read_text(encoding="utf-8"))
            pats = data.get("invariant_strip_regex", [])
            if isinstance(pats, list) and pats:
                return pats
        except Exception:
            pass
    return list(FALLBACK_STRIP_PATTERNS)


def sanitize_raw_caption(raw_text: str, strip_patterns: list[str]) -> str:
    """Clean conversational prefixes and strip invariant biometric descriptors."""
    cleaned = raw_text.strip()
    cleaned = re.sub(
        r"^(?:[Aa]\s+)?(?:photograph|photo|close-up(?:\s+portrait)?|portrait|full-body\s+shot|medium\s+shot)?\s+of\s+(?:vespera|a\s+woman)[,\s]*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"^(?:the\s+subject\s+is|the\s+woman\s+is)\s+", "", cleaned, flags=re.IGNORECASE)

    for pat in strip_patterns:
        try:
            cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE)
        except re.error:
            pass

    cleaned = re.sub(r",\s*,+", ",", cleaned)
    cleaned = re.sub(r"^\s*,\s*", "", cleaned)
    cleaned = re.sub(r"\s*,\s*$", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def run_captioning(
    target_dir: Path,
    trigger_prefix: str = "vespera, ",
    overwrite: bool = False,
    model_id: str = DEFAULT_MODEL_ID,
    vespera_json: Path = DEFAULT_VESPERA_JSON,
) -> tuple[int, int]:
    """Run JoyCaption Alpha Two 4-bit NF4 across pending PNGs in target_dir."""
    import torch
    from transformers import AutoProcessor, BitsAndBytesConfig, LlavaForConditionalGeneration

    if not target_dir.exists() or not target_dir.is_dir():
        raise FileNotFoundError(f"Target directory does not exist: {target_dir}")

    all_images = sorted(target_dir.glob("*.png"))
    if overwrite:
        pending_images = all_images
    else:
        pending_images = [img for img in all_images if not img.with_suffix(".txt").exists()]

    print("=" * 70, flush=True)
    print("JOYCAPTION ALPHA TWO BATCH RUNNER", flush=True)
    print(f"Target Directory : {target_dir}", flush=True)
    print(f"Model ID         : {model_id}", flush=True)
    print(f"Trigger Prefix   : '{trigger_prefix}'", flush=True)
    print(f"Total PNGs       : {len(all_images)}", flush=True)
    print(f"Pending Captions : {len(pending_images)}", flush=True)
    print("=" * 70, flush=True)

    if not pending_images:
        print("[+] All images already have captions. Nothing to process.", flush=True)
        return 0, 0

    strip_patterns = load_strip_regexes(vespera_json)

    print("[*] Loading 4-bit NF4 JoyCaption model onto CUDA...", flush=True)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
    )
    processor = AutoProcessor.from_pretrained(model_id)
    model = LlavaForConditionalGeneration.from_pretrained(
        model_id,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=torch.bfloat16,
    )
    model.eval()
    print("[+] JoyCaption model loaded successfully.", flush=True)

    convo = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_PROMPT},
    ]
    convo_string = processor.apply_chat_template(convo, tokenize=False, add_generation_prompt=True)

    success_count = 0
    error_count = 0
    t_start = time.time()

    for idx, img_path in enumerate(pending_images, 1):
        t0 = time.time()
        txt_path = img_path.with_suffix(".txt")
        try:
            image = Image.open(img_path).convert("RGB")
            inputs = processor(
                text=[convo_string],
                images=[image],
                return_tensors="pt",
            ).to("cuda")
            inputs["pixel_values"] = inputs["pixel_values"].to(torch.bfloat16)

            with torch.inference_mode():
                output_ids = model.generate(
                    **inputs,
                    max_new_tokens=120,
                    do_sample=False,
                )

            input_len = inputs.input_ids.shape[1]
            generated_ids = output_ids[0][input_len:]
            raw_caption = processor.tokenizer.decode(
                generated_ids,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=False,
            ).strip()

            refined = sanitize_raw_caption(raw_caption, strip_patterns)
            if trigger_prefix and not refined.lower().startswith(trigger_prefix.strip().lower()):
                final_text = f"{trigger_prefix}{refined}"
            else:
                final_text = refined

            txt_path.write_text(final_text, encoding="utf-8")
            success_count += 1
            dt = time.time() - t0
            print(
                f"[{idx}/{len(pending_images)}] ({idx / len(pending_images) * 100:.1f}%) "
                f"Captioned {img_path.name} ({dt:.2f}s)",
                flush=True,
            )
        except Exception as exc:
            error_count += 1
            print(f"[!] Error processing {img_path.name}: {exc}", flush=True)

    elapsed_min = (time.time() - t_start) / 60.0
    print(f"[+] Completed JoyCaption run in {elapsed_min:.2f}m: {success_count} ok, {error_count} errors.", flush=True)
    return success_count, error_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Run JoyCaption Alpha Two over a dataset folder.")
    parser.add_argument("--target-dir", required=True, help="Directory containing staged PNG files.")
    parser.add_argument("--trigger", default="vespera, ", help="Trigger prefix prepended to captions.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing .txt captions.")
    parser.add_argument("--model-id", default=DEFAULT_MODEL_ID, help="HuggingFace model ID.")
    parser.add_argument("--vespera-json", default=str(DEFAULT_VESPERA_JSON), help="Path to character strip regex JSON.")
    args = parser.parse_args()

    _, errors = run_captioning(
        target_dir=Path(args.target_dir),
        trigger_prefix=args.trigger,
        overwrite=args.overwrite,
        model_id=args.model_id,
        vespera_json=Path(args.vespera_json),
    )
    if errors > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
