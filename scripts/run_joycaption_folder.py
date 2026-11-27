"""
scripts/run_joycaption_folder.py
================================
Parameterized, resume-capable JoyCaption Beta One batch captioner for any
user-specified dataset staging directory.

Uses JoyCaption Beta One (4-bit NF4 on RTX 4070 12GB) with native character-LoRA
instruction directives + grammar-safe invariant biometric dissociation:
1. Scans --target-dir for *.png images.
2. Skips already-captioned images unless --overwrite is passed.
3. Uses JoyCaption Beta One's trained prompt format (character naming as trigger,
   unchangeable-attribute exclusion, lighting & camera angle, formal medium prose).
4. Strips any leaked hair-color/curl/indigo, skin-tone, eye-color, or body-build
   descriptors via data/characters/vespera.json regexes while preserving variable
   traits (outfits/fabrics, pantyhose, nude for T2, hair styling, variable makeup).
5. Writes clean UTF-8 .txt pairs and prints an automated Leak & Word-Count Audit.
"""

import argparse
import json
import random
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

DEFAULT_MODEL_ID = "fancyfeast/llama-joycaption-beta-one-hf-llava"
DEFAULT_VESPERA_JSON = Path(__file__).resolve().parent.parent / "data" / "characters" / "vespera.json"
DEFAULT_TARGET_WORDS = 110

# JoyCaption Beta One's exact trained system prompt
SYSTEM_PROMPT = "You are a helpful image captioner."

FALLBACK_STRIP_PATTERNS = [
    r"\bvespera\b",
    r"\bhazel[- ]green eyes\b",
    r"\bhigh cheekbones\b",
    r"\bbutton nose\b",
    r"\bcupid'?s bow\b",
    r"\bbeauty mark\b",
    r"\b3[bB]/3[cC](?: spiral)?(?: corkscrew)? curls\b",
    r"\bneutral[- ]warm olive(?: skin| complexion)?\b",
    r"\b(?:an?\s+)?(?:voluptuous|curvy|athletic)?\s*hourglass(?:\s+(?:figure|silhouette|physique|body))?\b",
    r"\b(?:a\s+)?(?:curvy|voluptuous|athletic|toned)\s+(?:physique|figure|body|build|frame)\b",
    r"\b(?:small|medium(?:[- ]sized)?|large|full|firm|perky|ample|round|natural)\s+(?:breasts|bust|chest)\b",
    r"\b(?:a\s+)?(?:light[- ]brown|medium[- ]brown|dark[- ]brown|tan|tanned|olive|warm[- ]olive|brown|dark|fair|bronzed|sun[- ]kissed|mediterranean)\s+(?:complexion|skin(?:\s+tone)?)\b",
    r"\b(?:long|short|thick|voluminous|curly|wavy|spiraled?|corkscrew|dark|black|jet[- ]black|brown|purple[- ](?:streaked|tipped|tinted|highlighted)|indigo[- ](?:streaked|tipped|tinted|highlighted)|multi[- ]colored)(?:[,\s]+(?:and\s+)?(?:long|short|thick|voluminous|curly|wavy|spiraled?|corkscrew|dark|black|jet[- ]black|brown|purple[- ](?:streaked|tipped|tinted|highlighted)|indigo[- ](?:streaked|tipped|tinted|highlighted)|multi[- ]colored))*\s+(?:hair|curls|ringlets)\b",
    r"\b(?:with\s+)?(?:subtle\s+|fine\s+|vivid\s+)?(?:purple|electric[- ]indigo|indigo|violet|blue)\s+(?:highlights|streaks|tips|strands|undertones|sheen)\b",
    r"\b(?:deep\s+|bright\s+|captivating\s+)?(?:almond[- ]shaped\s+)?(?:green|hazel(?:-green)?|dark\s+brown|brown)\s+eyes\b",
]


def build_beta_one_prompt(trigger_name: str, target_words: int = DEFAULT_TARGET_WORDS) -> str:
    """Build JoyCaption Beta One's exact trained user prompt with character-LoRA extra options."""
    name = trigger_name.strip(" ,") or "vespera"
    return (
        f"Write a descriptive caption for this image in a formal tone within {target_words} words. "
        f"If there is a person/character in the image you must refer to them as {name}. "
        "Do NOT include information about people/characters that cannot be changed "
        "(like ethnicity, gender, etc), but do still include changeable attributes (like hair style). "
        "Include information about lighting. "
        "Include information about camera angle. "
        "Avoid meta-descriptive phrases."
    )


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


def sanitize_raw_caption(raw_text: str, strip_patterns: list[str], trigger_name: str = "vespera") -> str:
    """Clean meta-prefixes and strip invariant biometric/hair-color descriptors without mangling grammar."""
    cleaned = raw_text.strip()
    trig = trigger_name.strip(" ,") or "vespera"

    # 1. Strip meta-openers ("A photograph of...", "This image shows...", "Close-up portrait of...")
    # Preserve 'nude' if the opener was "A photograph of a nude woman..."
    nude_opener = re.match(
        r"^(?:[Aa]\s+)?(?:photograph|photo|image|close-up(?:\s+portrait)?|portrait|full-body\s+shot|medium\s+shot)\s+of\s+a\s+nude\s+(?:young\s+)?woman\b[,\s]*",
        cleaned,
        flags=re.IGNORECASE,
    )
    if nude_opener:
        cleaned = "nude, " + cleaned[nude_opener.end():]
    else:
        cleaned = re.sub(
            r"^(?:[Aa]\s+)?(?:photograph|photo|image|close-up(?:\s+portrait)?|portrait|full-body\s+shot|medium\s+shot)\s+of\s+(?:a\s+(?:(?:young|curvy|voluptuous|smiling|seated|standing|kneeling|reclining|attractive|beautiful)\s+)*woman|"
            + re.escape(trig)
            + r")\b[,\s]*",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )
        cleaned = re.sub(
            r"^(?:this\s+(?:image|photograph|photo)\s+(?:shows|depicts|features|captures)\s+|in\s+this\s+(?:image|photograph|photo)[,\s]+)",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )

    cleaned = re.sub(r"^(?:the\s+subject\s+is|the\s+woman\s+is)\s+", "", cleaned, flags=re.IGNORECASE)

    # 2. Strip invariant biometric, skin-tone, eye-color, body-build, and hair-color/curl descriptors
    # Keep trigger word intact inside sentences if Beta One used it naturally, strip only biometric patterns
    for pat in strip_patterns:
        if pat.strip() in (r"\bvespera\b", rf"\b{re.escape(trig)}\b"):
            continue
        try:
            cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE)
        except re.error:
            pass

    # 3. Clean dangling clauses & grammar artifacts left behind by stripped traits
    # Strip leftover "featuring" opener from "A portrait featuring vespera..."
    cleaned = re.sub(r"^(?:featuring)\b[,\s.]*", "", cleaned, flags=re.IGNORECASE)

    # Fix broken subject+verb collisions left when hair/body phrases were removed
    cleaned = re.sub(rf"\b({re.escape(trig)}|she|he|they)\s+has\s+wears\b", r"\1 wears", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(rf"\b({re.escape(trig)}|she|he|they)\s+has\s+styled\b", r"\1's hair is styled", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(rf"\b({re.escape(trig)}|she|he|they)\s+has,\s*wearing\b", r"\1 is wearing", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(rf"\b({re.escape(trig)}|she|he|they)\s+has,\s*with\b", r"\1 is shown with", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(rf"\b({re.escape(trig)}|she|he|they)\s+has\s+her\s+face\s+is\b", r"\1's face is", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:and\s+)?she\s+has\s+with\s+prominent\s+breasts(?:\s+and\s+buttocks)?\b", "", cleaned, flags=re.IGNORECASE)

    # Strip remaining skin-color/tone clauses (keeping neutral lighting/wet skin intact)
    cleaned = re.sub(
        r"\b(?:vespera's|her)\s+skin\s+is\s+(?:smooth\s+and\s+)?(?:lightly\s+|warmly\s+|sun[- ]?)?(?:tanned|tan|olive|brown|dark|fair|bronzed|golden)[^.]*\.",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(
        r",?\s*which\s+has\s+a\s+(?:light|medium|dark|warm|olive|tan|brown|fair)\s+skin\s+tone\b",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    # Strip remaining curl/hair-texture and body-build sentences
    cleaned = re.sub(r"[^.]*\b(?:tight\s+curls?|visible\s+curls?|individual\s+curls?|each\s+curl|curls'?\s+depth|texture\s+of\s+her\s+is)\b[^.]*\.", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[^.]*\b(?:her\s+breasts\s+are|full[- ]figured\s+body|curvy,?\s+full[- ]figured|prominent\s+breasts)\b[^.]*\.", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bcurvy\s+(hips|body|figure|frame)\b", r"\1", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bthe\s+is\s+detailed,\s*and\s+", "", cleaned, flags=re.IGNORECASE)

    # Restore generic "hair" if hair-color/curl stripping left "Her is styled..." or "her cascades..."
    cleaned = re.sub(
        r"\b(her|their|his)\s+(is\s+styled|is\s+pulled|is\s+swept|is\s+tied|is\s+parted|is\s+gathered|is\s+worn|cascades?|falls?|tumbles?|frames?)\b",
        r"\1 hair \2",
        cleaned,
        flags=re.IGNORECASE,
    )
    # e.g., "She has , , and a confident expression." -> "She has a confident expression."
    cleaned = re.sub(r"\bwith\s*(?:,\s*|\s+and\s*|\s*\.)", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:she|he|they|" + re.escape(trig) + r")\s+has\s*(?:a\s+)?(?:,\s*|\s+and\s*)*\.", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bhas\s*(?:,\s*)+", "has ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bhas\s+and\s+", "has ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"(?:,\s*)+and\s*(?=[,.])", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r",\s*,\s*", ", ", cleaned)
    cleaned = re.sub(r",\s*\.", ".", cleaned)
    cleaned = re.sub(r"\.\s*\.", ".", cleaned)
    cleaned = re.sub(r"\s+([.,;:])", r"\1", cleaned)
    cleaned = re.sub(r"^\s*[,.\-;:]+\s*", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = re.sub(r"^(?:and|with|of\s+a\s+\w+\s+woman)\s*[,.]?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.strip(" ,")

    # 4. Normalize trigger word casing (Vespera -> vespera)
    cleaned = re.sub(rf"\b{re.escape(trig)}\b", trig, cleaned, flags=re.IGNORECASE)
    return cleaned


def format_final_caption(refined: str, trigger_prefix: str) -> str:
    """Ensure the caption cleanly starts with the trigger word without doubling it or breaking syntax."""
    trig = trigger_prefix.strip(" ,")
    if not trig:
        return refined
    # If Beta One already started the sentence with "vespera is..." / "vespera wears..." / "vespera, ..."
    if re.match(rf"^{re.escape(trig)}\b", refined, flags=re.IGNORECASE):
        rest = refined[len(trig):].lstrip()
        if not rest:
            return trig
        if rest.startswith(","):
            return f"{trig}{rest}"
        # Keep natural verb flow ("vespera is standing...", "vespera wears...") without awkward comma
        if re.match(r"^(?:is|wears|stands|sits|kneels|leans|lies|poses|holds|looks|gazes|walks|lounges|reclines|smiles)\b", rest, flags=re.IGNORECASE):
            return f"{trig} {rest}"
        return f"{trig}, {rest}"
    return f"{trigger_prefix}{refined}"


def audit_captions(target_dir: Path, strip_patterns: list[str], trigger_name: str = "vespera") -> dict:
    """Run an automated quality & biometric-leak audit across all .txt files in target_dir."""
    txts = sorted(target_dir.glob("*.txt"))
    if not txts:
        return {"count": 0}

    word_counts: list[int] = []
    short_files: list[str] = []
    leak_hits: list[tuple[str, str]] = []
    artifact_hits: list[str] = []

    check_pats = [
        p for p in strip_patterns
        if p.strip() not in (r"\bvespera\b", rf"\b{re.escape(trigger_name)}\b")
    ]

    for t in txts:
        text = t.read_text(encoding="utf-8", errors="replace").strip()
        wc = len(text.split())
        word_counts.append(wc)
        if wc < 20:
            short_files.append(f"{t.name} ({wc}w)")
        if re.search(r"\bof a \w+ woman\b|,\s*,|\.\s*\.|^\s*vespera,\s*vespera\b", text, re.IGNORECASE):
            artifact_hits.append(t.name)
        for pat in check_pats:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                leak_hits.append((t.name, m.group(0)))
                break

    summary = {
        "count": len(txts),
        "min_words": min(word_counts),
        "avg_words": round(sum(word_counts) / len(word_counts), 1),
        "max_words": max(word_counts),
        "short_count": len(short_files),
        "leak_count": len(leak_hits),
        "artifact_count": len(artifact_hits),
    }

    print("\n" + "=" * 70, flush=True)
    print("CAPTION QUALITY & BIOMETRIC LEAK AUDIT", flush=True)
    print(
        f"Files: {summary['count']} | Words (min/avg/max): "
        f"{summary['min_words']} / {summary['avg_words']} / {summary['max_words']}",
        flush=True,
    )
    print(
        f"Short (<20w): {summary['short_count']} | "
        f"Biometric/Hair Leaks: {summary['leak_count']} | "
        f"Grammar Artifacts: {summary['artifact_count']}",
        flush=True,
    )
    if leak_hits:
        print(f"  [!] Sample leaks: {leak_hits[:5]}", flush=True)
    if short_files:
        print(f"  [!] Short captions: {short_files[:5]}", flush=True)
    if artifact_hits:
        print(f"  [!] Grammar artifacts: {artifact_hits[:5]}", flush=True)

    sample_files = random.sample(txts, min(3, len(txts)))
    print("--- Spot-Check Samples ---", flush=True)
    for sf in sample_files:
        print(f"  [{sf.name}]: {sf.read_text(encoding='utf-8', errors='replace').strip()}", flush=True)
    print("=" * 70, flush=True)
    return summary


def run_captioning(
    target_dir: Path,
    trigger_prefix: str = "vespera, ",
    overwrite: bool = False,
    model_id: str = DEFAULT_MODEL_ID,
    vespera_json: Path = DEFAULT_VESPERA_JSON,
    target_words: int = DEFAULT_TARGET_WORDS,
) -> tuple[int, int]:
    """Run JoyCaption Beta One 4-bit NF4 across pending PNGs in target_dir."""
    import torch
    from transformers import AutoProcessor, BitsAndBytesConfig, LlavaForConditionalGeneration

    if not target_dir.exists() or not target_dir.is_dir():
        raise FileNotFoundError(f"Target directory does not exist: {target_dir}")

    all_images = sorted(target_dir.glob("*.png"))
    if overwrite:
        pending_images = all_images
    else:
        pending_images = [img for img in all_images if not img.with_suffix(".txt").exists()]

    trigger_name = trigger_prefix.strip(" ,") or "vespera"
    user_prompt = build_beta_one_prompt(trigger_name, target_words=target_words)

    print("=" * 70, flush=True)
    print("JOYCAPTION BETA ONE BATCH RUNNER (4-BIT NF4)", flush=True)
    print(f"Target Directory : {target_dir}", flush=True)
    print(f"Model ID         : {model_id}", flush=True)
    print(f"Trigger Prefix   : '{trigger_prefix}' (Name: '{trigger_name}')", flush=True)
    print(f"Target Length    : ~{target_words} words (Medium Descriptive Formal)", flush=True)
    print(f"Total PNGs       : {len(all_images)}", flush=True)
    print(f"Pending Captions : {len(pending_images)}", flush=True)
    print("=" * 70, flush=True)

    strip_patterns = load_strip_regexes(vespera_json)

    if not pending_images:
        print("[+] All images already have captions. Running audit only...", flush=True)
        audit_captions(target_dir, strip_patterns, trigger_name=trigger_name)
        return 0, 0

    print("[*] Loading 4-bit NF4 JoyCaption Beta One model onto CUDA...", flush=True)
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
    print("[+] JoyCaption Beta One model loaded successfully.", flush=True)

    convo = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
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
                    max_new_tokens=220,
                    do_sample=False,
                    repetition_penalty=1.05,
                )

            input_len = inputs.input_ids.shape[1]
            generated_ids = output_ids[0][input_len:]
            raw_caption = processor.tokenizer.decode(
                generated_ids,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=False,
            ).strip()

            refined = sanitize_raw_caption(raw_caption, strip_patterns, trigger_name=trigger_name)
            final_text = format_final_caption(refined, trigger_prefix)

            txt_path.write_text(final_text, encoding="utf-8")
            success_count += 1
            dt = time.time() - t0
            print(
                f"[{idx}/{len(pending_images)}] ({idx / len(pending_images) * 100:.1f}%) "
                f"Captioned {img_path.name} ({len(final_text.split())}w, {dt:.2f}s)",
                flush=True,
            )
        except Exception as exc:
            error_count += 1
            print(f"[!] Error processing {img_path.name}: {exc}", flush=True)

    elapsed_min = (time.time() - t_start) / 60.0
    print(f"[+] Completed JoyCaption Beta One run in {elapsed_min:.2f}m: {success_count} ok, {error_count} errors.", flush=True)
    audit_captions(target_dir, strip_patterns, trigger_name=trigger_name)
    return success_count, error_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Run JoyCaption Beta One over a dataset folder.")
    parser.add_argument("--target-dir", required=True, help="Directory containing staged PNG files.")
    parser.add_argument("--trigger", default="vespera, ", help="Trigger prefix prepended to captions.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing .txt captions.")
    parser.add_argument("--model-id", default=DEFAULT_MODEL_ID, help="HuggingFace model ID.")
    parser.add_argument("--vespera-json", default=str(DEFAULT_VESPERA_JSON), help="Path to character strip regex JSON.")
    parser.add_argument("--target-words", type=int, default=DEFAULT_TARGET_WORDS, help="Target word budget (default: 110).")
    args = parser.parse_args()

    _, errors = run_captioning(
        target_dir=Path(args.target_dir),
        trigger_prefix=args.trigger,
        overwrite=args.overwrite,
        model_id=args.model_id,
        vespera_json=Path(args.vespera_json),
        target_words=args.target_words,
    )
    if errors > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
