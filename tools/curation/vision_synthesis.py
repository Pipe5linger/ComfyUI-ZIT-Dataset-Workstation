"""
Grounded two-stage vision synthesis for the Vespera Curation Studio.

Stage 0 - Canary : proves the VLM really receives pixels (solid-colour test image).
Stage 1 - Per image : each crop (and downscaled full render for body tiers) is analysed in its own
                      call with a JSON *schema* (no example values to parrot). A local PIL
                      brightness measurement cross-checks the model's claim.
Stage 2 - Synthesis : text-only model turns the grounded findings + director guidance into
                      slider adjustments / LoRA swaps. Output is validated against the real recipe
                      and LoRA catalog; template echoes trigger one retry.

Everything is appended to data/synthesis.log.
"""

import io
import re
import json
import time
import base64
import urllib.request
import urllib.error
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from PIL import Image, ImageStat

OLLAMA_URL = "http://127.0.0.1:11434"
LOG_PATH = Path(__file__).resolve().parents[2] / "data" / "synthesis.log"

TEMPLATE_ECHO_MARKERS = [
    "detailed observations of what makes",
    "observation contrasting facial acutance",
    "observation regarding dermal texture",
    "specific failure modes and drift identified",
    "core contrast between accepted",
    "detailed explanation linking contrastive evidence",
]

FACE_DIMS = [
    "eye_geometry", "dermal_pore_acutance", "lip_and_expression",
    "bone_structure", "hair_fidelity", "skin_undertones",
]


def synth_log(msg: str) -> None:
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass


def _ollama(model: str, prompt: str, schema: dict, images: Optional[List[str]] = None,
            timeout: float = 150.0, keep_alive: str = "2m", num_predict: int = 700,
            temperature: float = 0.15, num_ctx: int = 8192) -> dict:
    payload = {
        "model": model,
        "prompt": prompt,
        "format": schema,
        "stream": False,
        "options": {
            "num_predict": num_predict,
            "temperature": temperature,
            "num_ctx": num_ctx,
        },
        "keep_alive": keep_alive,
    }
    if images:
        payload["images"] = images
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    return json.loads(raw.get("response", "{}"))


def _installed_models() -> List[str]:
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=3.0) as resp:
            return [m.get("name", "") for m in json.loads(resp.read().decode("utf-8")).get("models", [])]
    except Exception:
        return []


def pick_text_model(vision_model: str, preferred: str = "hermes3:8b") -> str:
    inst = _installed_models()
    for m in inst:
        if m == preferred or m.startswith(preferred) or preferred in m:
            return m
    return vision_model


def _b64_file(path: Path, max_side: Optional[int] = None) -> str:
    if max_side:
        with Image.open(path) as im:
            im = im.convert("RGB")
            im.thumbnail((max_side, max_side))
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=88)
            return base64.b64encode(buf.getvalue()).decode("utf-8")
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def _measured_brightness(path: Path) -> str:
    with Image.open(path) as im:
        lum = ImageStat.Stat(im.convert("L")).mean[0]
    return "dark" if lum < 85 else "bright" if lum > 165 else "medium"


_VERIFIED_CANARY_MODELS: Dict[str, float] = {}


def canary_check(model: str) -> bool:
    """Send solid colour swatches; the model must name them or it is not seeing pixels."""
    now = time.time()
    if model in _VERIFIED_CANARY_MODELS and (now - _VERIFIED_CANARY_MODELS[model]) < 1800.0:
        synth_log(f"CANARY cache hit for model={model} (verified {int(now - _VERIFIED_CANARY_MODELS[model])}s ago)")
        return True

    tests = [((220, 20, 20), "red"), ((20, 40, 220), "blue")]
    schema = {"type": "object", "properties": {"dominant_colour": {"type": "string", "enum": ["red", "green", "blue", "yellow", "black", "white", "other"]}},
              "required": ["dominant_colour"]}
    passed = 0
    for rgb, expected in tests:
        buf = io.BytesIO()
        Image.new("RGB", (96, 96), rgb).save(buf, format="PNG")
        try:
            res = _ollama(model, "What single colour fills this image?", schema,
                          images=[base64.b64encode(buf.getvalue()).decode("utf-8")],
                          timeout=90.0, num_predict=40, temperature=0.0)
            got = res.get("dominant_colour")
            synth_log(f"CANARY expected={expected} got={got}")
            if got == expected:
                passed += 1
        except Exception as e:
            synth_log(f"CANARY error: {e}")
    if passed == len(tests):
        _VERIFIED_CANARY_MODELS[model] = now
        return True
    return False


def _face_schema(include_body: bool = False) -> dict:
    props: Dict[str, Any] = {
        "brightness": {"type": "string", "enum": ["dark", "medium", "bright"]},
        "skin_description": {"type": "string"},
        "hair_description": {"type": "string"},
        "eye_description": {"type": "string"},
        "lighting_description": {"type": "string"},
        "plastic_or_waxy_skin": {"type": "boolean"},
        "parity_assessment": {"type": "string", "enum": ["EXCELLENT", "GOOD", "DRIFTING", "FAILED"]},
        "realism_assessment": {"type": "string", "enum": ["EXCELLENT", "GOOD", "DRIFTING", "FAILED"]},
        "rpg_tier": {"type": "string", "enum": ["A", "B", "C", "F"]},
        "verdict_rationale": {"type": "string"},
        "director_verification": {"type": "string"},
        "defects": {"type": "array", "items": {"type": "string"}},
    }
    for d in FACE_DIMS:
        props[d] = {"type": "integer", "minimum": 1, "maximum": 100}
    if include_body:
        props["body_description"] = {"type": "string"}
        props["clothing_description"] = {"type": "string"}
        props["pose_description"] = {"type": "string"}
        props["hourglass_silhouette"] = {"type": "integer", "minimum": 0, "maximum": 100}
    return {"type": "object", "properties": props, "required": list(props.keys())}


def _body_schema() -> dict:
    props = {
        "body_description": {"type": "string"},
        "clothing_description": {"type": "string"},
        "pose_description": {"type": "string"},
        "hourglass_silhouette": {"type": "integer"},
        "defects": {"type": "array", "items": {"type": "string"}},
    }
    return {"type": "object", "properties": props, "required": list(props.keys())}


FACE_PROMPT = (
    "You are an expert biometric and photorealism judge inspecting candidate images of character 'Vespera'. "
    "Evaluate across two independent physical axes:\n\n"
    "1. IDENTITY PARITY (Target Character Biometrics):\n"
    "   - Eyes: Deep hazel-green almond-shaped eyes with soft-smudged smoky eyeliner.\n"
    "   - Face & Lips: Sculpted cheekbones, elegant soft-tapered button nose, natural facial asymmetry, full satin lips with tiny beauty mark beside upper-left lip corner.\n"
    "   - Hair: Voluminous jet-black 3B/3C spiral corkscrew curls with fine interwoven electric-indigo highlights.\n"
    "   - Complexion: Luminous warm olive skin tone retaining natural micro-pores and golden undertones.\n\n"
    "2. PHOTOREALISM (Optical & Dermal Fidelity):\n"
    "   - Micro-texture: Visible pores, natural skin grain, specular dermal highlights on cheekbones/collarbones.\n"
    "   - Optical coherence: Natural sub-surface scattering; zero plastic, porcelain doll, airbrushed, or CGI sheen.\n\n"
    "CLASSIFY INTO EXACT RPG TIER ACCORDING TO THESE RULES:\n"
    "- Tier A (Dual Convergence): Parity is EXCELLENT and Realism is EXCELLENT. Matches Vespera's exact invariants and looks like raw photographic 35mm capture.\n"
    "- Tier B (Likeness Drift): Realism is GOOD/EXCELLENT (100% genuine human skin and lighting), but Facial/Body Parity is DRIFTING (different face geometry, wrong eye shape/color, or missing beauty mark).\n"
    "- Tier C (Synthetic Mask): Facial Parity is GOOD (clearly recognizable as Vespera), but Realism is DRIFTING/FAILED (plastic, waxy, airbrushed skin, blown-out flat lighting, or CGI appearance).\n"
    "- Tier F (Total Divergence): Both Facial Parity has DRIFTED and Realism has DRIFTED (severe diffusion artifacts, uncanny valley, or unrecognizable likeness).\n\n"
    "Provide factual descriptions: skin_description, hair_description, eye_description, lighting_description. "
    "Classify brightness (dark/medium/bright), whether skin has plastic_or_waxy_skin (true/false), parity_assessment, realism_assessment, rpg_tier, verdict_rationale. "
    "In director_verification, treat any human director critique as infallible ground truth. Describe specifically what visual pixel features in the candidate image demonstrate and support this critique so downstream models can compensate (if none provided, output 'N/A'). "
    "List any defects (empty array if none), and rate eye_geometry, dermal_pore_acutance, lip_and_expression, bone_structure, hair_fidelity, and skin_undertones from 1 to 100."
)

BODY_PROMPT = (
    "You are inspecting ONE full render. Look only at this image. Describe the body shape, the clothing and the pose "
    "literally in one short sentence each. Score hourglass_silhouette 0-100 (waist-to-hip definition, natural soft-tissue realism). "
    "List visible defects or an empty list."
)


def analyze_images(items: List[dict], role: str, crops_dir: Path, vault_crops_dir: Path,
                   workspace_dir: Path, vision_model: str, active_tier: str,
                   is_final_batch: bool = False) -> List[dict]:
    results = []
    total_items = len(items)
    for idx, item in enumerate(items):
        is_last_item = is_final_batch and (idx == total_items - 1)
        keep_alive = "0" if is_last_item else "2m"

        cfname = item.get("crop_filename") or ""
        cp = crops_dir / cfname
        if not cfname or not cp.exists():
            alt = crops_dir / f"crop_{item.get('filename')}"
            vault = vault_crops_dir / cfname
            cp = alt if alt.exists() else vault

        full_fname = item.get("filename") or ""
        full = workspace_dir / full_fname if full_fname else None
        director_note = (item.get("director_note") or "").strip()

        rec: Dict[str, Any] = {
            "role": role, 
            "slot_id": item.get("slot_id"), 
            "rpg_tier": item.get("rpg_tier"),
            "set_id": item.get("set_id"), 
            "crop_filename": cp.name if (cp and cp.exists()) else cfname,
            "filename": full_fname,
            "director_note": director_note,
            "face": None, 
            "body": None, 
            "brightness_match": None
        }

        # Dual-Image Input: High-Acutance Face Crop (Image 1) + Holistic Full Render (Image 2)
        images = []
        if cp and cp.exists():
            images.append(_b64_file(cp))
        if full and full.exists():
            images.append(_b64_file(full, max_side=768))

        include_body = (active_tier != "T1")
        if images:
            try:
                prompt = FACE_PROMPT
                if len(images) > 1:
                    prompt += (
                        "\n\nDUAL-IMAGE INPUT SUPPLIED:\n"
                        "- Image 1: High-acutance 1:1 facial crop (inspect micro dermal pores, specular highlights, eyeliner, lips, and facial bone structure).\n"
                        "- Image 2: Full-frame render (inspect silhouette proportions, posture, clothing drape, lighting consistency, and holistic composition)."
                    )
                if include_body:
                    prompt += (
                        "\n\nHOLISTIC BODY & SILHOUETTE EVALUATION (NON-T1 TIER):\n"
                        "Inspect Image 2 to evaluate full body anatomy: describe body_description, clothing_description, pose_description, "
                        "and score hourglass_silhouette (0-100: waist-to-hip definition, natural feminine contour, soft-tissue realism)."
                    )
                if director_note:
                    prompt += (
                        f"\n\nDIRECTOR CRITIQUE (INFALLIBLE GROUND TRUTH): '{director_note}'\n"
                        "Look at both the crop and the full image. In 'director_verification', treat this human director critique as absolute fact. "
                        "Detail the exact pixel evidence (e.g. skin acutance, makeup excess, age appearance, proportions, or facial drift) that exhibits this flaw so the downstream reasoning engine can compensate."
                    )
                else:
                    prompt += "\n\nNo specific director critique provided for this image (output 'N/A' in 'director_verification')."

                face = _ollama(vision_model, prompt, _face_schema(include_body=include_body),
                               images=images, num_predict=650 if include_body else 550, keep_alive=keep_alive)
                measured = _measured_brightness(cp) if (cp and cp.exists()) else "medium"
                rec["face"] = face
                rec["brightness_match"] = (face.get("brightness") == measured)
                rec["measured_brightness"] = measured

                if include_body:
                    rec["body"] = {
                        "body_description": face.get("body_description", ""),
                        "clothing_description": face.get("clothing_description", ""),
                        "pose_description": face.get("pose_description", ""),
                        "hourglass_silhouette": face.get("hourglass_silhouette", 0),
                        "defects": []
                    }

                synth_log(f"IMG {role} slot={rec['slot_id']} tier={rec['rpg_tier']} file={rec['crop_filename']} "
                          f"note='{director_note}' verification='{face.get('director_verification')}' "
                          f"claimed_brightness={face.get('brightness')} measured={measured} "
                          f"skin='{face.get('skin_description')}' hair='{face.get('hair_description')}' defects={face.get('defects')}"
                          + (f" hourglass={rec['body'].get('hourglass_silhouette')}" if rec['body'] else ""))
            except Exception as e:
                synth_log(f"IMG FACE FAIL slot={rec['slot_id']} {rec['crop_filename']}: {e}")

        results.append(rec)
    return results


def _clamp_int(v: Any, lo: int = 0, hi: int = 100) -> int:
    try:
        return max(lo, min(hi, int(v)))
    except Exception:
        return 0


def _mean(vals: List[float]) -> float:
    vals = [v for v in vals if v is not None]
    return sum(vals) / len(vals) if vals else 0.0


def aggregate_scores(analyses: List[dict]) -> Dict[str, int]:
    """Biometric scores = mean of the model's per-image scores over the CHOSEN champions."""
    chosen = [a for a in analyses if a["role"] == "chosen" and a.get("face")]
    scores = {d: round(_mean([_clamp_int(a["face"].get(d)) for a in chosen])) for d in FACE_DIMS}
    body_vals = [_clamp_int(a["body"].get("hourglass_silhouette")) for a in analyses
                 if a["role"] == "chosen" and a.get("body")]
    scores["hourglass_silhouette"] = round(_mean(body_vals)) if body_vals else 0
    return scores


def build_observations(analyses: List[dict]) -> List[str]:
    obs = []
    for a in analyses:
        f, b = a.get("face"), a.get("body")
        vlm_tier = f.get("rpg_tier") if f else None
        vlm_parity = f.get("parity_assessment") if f else None
        vlm_realism = f.get("realism_assessment") if f else None
        vlm_verify = f.get("director_verification") if f else None
        d_note = a.get("director_note")

        tier_tag = f"user_tier={a.get('rpg_tier') or '?'}"
        if vlm_tier:
            tier_tag += f" | vlm_eval=Tier_{vlm_tier}(parity={vlm_parity}, realism={vlm_realism})"
        tag = f"Slot #{a['slot_id']} ({a['role']}, {tier_tag})"

        parts = []
        if d_note:
            parts.append(f"DIRECTOR CRITIQUE: '{d_note}'")
            if vlm_verify and vlm_verify.upper() != "N/A":
                parts.append(f"VLM PIXEL EVIDENCE: '{vlm_verify}'")
        if f:
            parts.append(f"skin: {f.get('skin_description')}")
            parts.append(f"hair: {f.get('hair_description')}")
            if f.get("plastic_or_waxy_skin"):
                parts.append("PLASTIC/WAXY TEXTURE DETECTED")
            if f.get("verdict_rationale"):
                parts.append(f"vlm_verdict: {f.get('verdict_rationale')}")
            if f.get("defects"):
                parts.append("defects: " + ", ".join(map(str, f["defects"])))
        if b:
            parts.append(f"body: {b.get('body_description')}")
            parts.append(f"clothing: {b.get('clothing_description')}")
            if b.get("defects"):
                parts.append("body_defects: " + ", ".join(map(str, b["defects"])))
        if parts:
            obs.append(f"{tag} - " + "; ".join(parts))
    return obs


def _synthesis_schema(set_ids: List[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "thinking_scratchpad": {"type": "string"},
            "director_compliance_score": {"type": "integer"},
            "contrastive_critique": {"type": "object", "properties": {
                "chosen_strengths": {"type": "string"},
                "rejected_defects": {"type": "string"},
                "differential_summary": {"type": "string"}},
                "required": ["chosen_strengths", "rejected_defects", "differential_summary"]},
            "prompt_mutations": {"type": "object", "properties": {
                "positive_additions": {"type": "array", "items": {"type": "string"}},
                "negative_additions": {"type": "array", "items": {"type": "string"}}},
                "required": ["positive_additions", "negative_additions"]},
            "slider_adjustments": {"type": "array", "items": {"type": "object", "properties": {
                "set": {"type": "string", "enum": set_ids},
                "lora": {"type": "string"},
                "new_strength": {"type": "number"},
                "rationale": {"type": "string"}},
                "required": ["set", "lora", "new_strength", "rationale"]}},
            "lora_swaps": {"type": "array", "items": {"type": "object", "properties": {
                "set": {"type": "string", "enum": set_ids},
                "old_lora": {"type": "string"},
                "new_lora": {"type": "string"},
                "strength_model": {"type": "number"},
                "role": {"type": "string"},
                "rationale": {"type": "string"}},
                "required": ["set", "old_lora", "new_lora", "strength_model", "role", "rationale"]}},
            "winning_set_recommendation": {"type": "string", "enum": set_ids},
            "causal_reasoning": {"type": "string"},
        },
        "required": ["thinking_scratchpad", "director_compliance_score", "contrastive_critique", "prompt_mutations", "slider_adjustments",
                     "lora_swaps", "winning_set_recommendation", "causal_reasoning"],
    }


def _has_echo(obj: Any) -> bool:
    txt = json.dumps(obj).lower()
    return any(m in txt for m in TEMPLATE_ECHO_MARKERS)


def run_synthesis(*, items_top: List[dict], items_bottom: List[dict], director_guidance: str,
                  tier_def: dict, active_tier: str, leaderboard_text: str, char_sheet: dict,
                  catalog: Dict[str, List[str]], vision_model: str, text_model: str,
                  crops_dir: Path, vault_crops_dir: Path, workspace_dir: Path,
                  progress_cb: Optional[Callable[[str], None]] = None) -> dict:
    synth_log("=" * 70)
    synth_log(f"SYNTHESIS START tier={active_tier} vision={vision_model} text={text_model}")
    synth_log(f"DIRECTOR GUIDANCE RECEIVED: {director_guidance!r}")

    if progress_cb:
        progress_cb("Stage 0: Canary Verification")

    if not canary_check(vision_model):
        synth_log("ABORT: canary failed - vision model is not receiving/reading pixels")
        raise RuntimeError(
            f"Vision model '{vision_model}' failed the image canary test (cannot identify solid colours). "
            "Images are not reaching the model - refusing to run a blind synthesis.")

    total_images = len(items_top) + len(items_bottom)
    if progress_cb:
        progress_cb(f"Stage 1: Multimodal Vision Analysis (0/{total_images})")

    analyses = analyze_images(items_top, "chosen", crops_dir, vault_crops_dir, workspace_dir,
                              vision_model, active_tier, is_final_batch=(not items_bottom))
    if items_bottom:
        analyses += analyze_images(items_bottom, "rejected", crops_dir, vault_crops_dir, workspace_dir,
                                   vision_model, active_tier, is_final_batch=True)

    analysed = [a for a in analyses if a.get("face") or a.get("body")]
    if not analysed:
        synth_log("ABORT: no image could be analysed")
        raise RuntimeError("No crops/renders could be read and analysed - nothing to synthesize from.")

    checked = [a for a in analyses if a.get("brightness_match") is not None]
    matches = sum(1 for a in checked if a["brightness_match"])
    grounding = {"canary_passed": True, "images_analysed": len(analysed), "images_requested": len(analyses),
                 "brightness_checks": len(checked), "brightness_matches": matches}
    grounding["grounded"] = (not checked) or matches >= max(1, (len(checked) + 1) // 2)
    synth_log(f"GROUNDING {grounding}")

    biometric_scores = aggregate_scores(analyses)
    observations = build_observations(analyses)

    sets = tier_def.get("sets", {})
    set_ids = list(sets.keys()) or ["set_a"]
    sets_summary = {sid: {"name": s.get("name"), "loras": [
        {"lora": l.get("lora"), "model": l.get("strength_model")} for l in s.get("loras", [])]} for sid, s in sets.items()}
    cat_lines = [f"- {c}: {', '.join(v[:25])}" for c, v in catalog.items()
                 if c in ("Experimental", "Detailer", "Skin", "Realism", "Photo", "Lighting", "Body", "Master", "XXX") and v]

    prompt = f"""You are the LoRA synthesis architect for a photoreal character dataset (tier {active_tier}).
GROUNDED IMAGE FINDINGS (measured by Qwen vision model looking at each image with 2-axis Parity & Realism analysis):
{chr(10).join(observations)}

MEAN BIOMETRIC SCORES OF CHOSEN CHAMPIONS: {json.dumps(biometric_scores)}
SET FITNESS LEADERBOARD: {leaderboard_text or 'n/a'}
DIRECTOR LIKES: {json.dumps(char_sheet.get('director_likes', [])[-8:])}
DIRECTOR DISLIKES: {json.dumps(char_sheet.get('director_dislikes', [])[-8:])}

CURRENT DIRECTOR GUIDANCE (highest priority, address every line):
{director_guidance.strip() or '(none given)'}

CURRENT SETS AND SLIDERS:
{json.dumps(sets_summary, indent=1)}

AVAILABLE LORAS BY CATEGORY (new_lora MUST be copied exactly from this list):
{chr(10).join(cat_lines)}

2-AXIS & DIRECTOR FUSION DIRECTIVES:
- HIGHEST PRIORITY DIRECTIVE (DIRECTOR CRITIQUES): When grounded image findings contain a 'DIRECTOR CRITIQUE', treat that human critique as infallible ground truth. If the Director noted defects (e.g. eye contour, waxy sheen, hair volume, facial drift, or age/maturity), propose specific slider adjustments or LoRA swaps to resolve that exact critique.
- In 'thinking_scratchpad', perform step-by-step causal chain-of-thought planning: analyze the director critiques, evaluate which sliders/LoRAs cause the defect, and simulate the outcome of adjustments before setting final values.
- If findings indicate Tier B (Realism Good, Parity Drifting): Protect skin/lighting LoRAs; tighten prompt keywords or character LoRA strength to pull identity back.
- If findings indicate Tier C (Parity Good, Realism Drifting/Waxy): Protect character identity LoRAs; adjust skin/anti-plastic/analog realism LoRA sliders or swap realism/lighting LoRAs to eliminate plastic look.
- If findings indicate Tier F (Total Divergence): Heavily penalize the offending LoRA set, lower rogue experimental weights, or swap for more stable alternatives.
- Keep every rationale and critique field concise (1-2 sentences max).
- director_compliance_score MUST be an integer from 0 to 100.
- positive_additions and negative_additions MUST be short 2-5 word visual prompt tags only (never LoRA filenames or instructions).
- Body-Age_Slider controls facial maturity, bone-structure character, and cheekbone depth (optimal target ~0.20 to 0.28). Adjust it whenever the director asks for age, maturity, or facial character calibration.
- For other Body_* anatomy LoRAs (hourglass, hips, thighs, bust), adjust whenever the director asks to refine body silhouette, curves, or anatomy.
- If the director asks for new/experimental/detailer/lighting/realism LoRAs, propose lora_swaps using different LoRAs per set from AVAILABLE LORAS BY CATEGORY (safe strength_model 0.18-0.30)."""

    if progress_cb:
        progress_cb(f"Stage 2: Hermes Reasoning & Recipe Synthesis ({text_model})")

    synth: dict = {}
    for attempt in (1, 2):
        try:
            synth = _ollama(text_model, prompt, _synthesis_schema(set_ids), timeout=180.0,
                            num_predict=1600, temperature=0.2 if attempt == 1 else 0.45, keep_alive="0")
        except Exception as e:
            synth_log(f"SYNTH LLM ERROR attempt={attempt}: {e}")
            synth = {}
        if synth and not _has_echo(synth):
            break
        synth_log(f"SYNTH attempt {attempt} rejected (empty or template echo)")
    else:
        synth = {}
    synth_log(f"SYNTH RAW: {json.dumps(synth)[:2500]}")

    if progress_cb:
        progress_cb("Stage 3: Validating Recipe Mutations & Hardware Telemetry")

    all_catalog = {f for v in catalog.values() for f in v}
    sliders, swaps = [], []
    expanded_body_terms = r"\b(body|pawg|waist|hip|hips|thigh|thighs|bust|breast|breasts|ass|butt|figure|curves|silhouette|anatomy|proportions|weight)\b"
    body_mentioned = bool(re.search(expanded_body_terms, director_guidance.lower()))
    for adj in synth.get("slider_adjustments", []) or []:
        sid = adj.get("set")
        target = next((l for l in sets.get(sid, {}).get("loras", [])
                       if adj.get("lora") and (adj["lora"].lower() in l.get("lora", "").lower()
                                               or l.get("lora", "").lower() in adj["lora"].lower())), None)
        if not target:
            synth_log(f"DROP slider (lora not in set): {adj}")
            continue
        
        target_name_lower = target.get("lora", "").lower()
        is_age_slider = "age" in target_name_lower
        is_body_anatomy = target_name_lower.startswith(("body_", "body-")) and not is_age_slider

        # Body-Age_Slider is an age/dermal maturity slider and must NEVER be blocked by body silhouette checks.
        # Other Body_* anatomical sliders are protected unless anatomy was mentioned in guidance.
        if is_body_anatomy and not body_mentioned:
            synth_log(f"DROP slider (Body_* anatomy protected unless body mentioned): {adj}")
            continue
        new_s = max(0.05, min(1.0, float(adj.get("new_strength", 0))))
        old_s = float(target.get("strength_model", 0))
        sliders.append({"set": sid, "lora": target["lora"], "old_strength": old_s, "new_strength": round(new_s, 2),
                        "action": "BOOST" if new_s >= old_s else "REDUCE", "rationale": adj.get("rationale", "")})
    for sw in synth.get("lora_swaps", []) or []:
        nl = sw.get("new_lora", "")
        if nl not in all_catalog:
            synth_log(f"DROP swap (new_lora not in catalog): {sw}")
            continue
        m = max(0.15, min(0.35, float(sw.get("strength_model", 0.25))))
        swaps.append({"set": sw.get("set"), "action": "SWAP", "old_lora": sw.get("old_lora", ""), "new_lora": nl,
                      "strength_model": round(m, 2), "strength_clip": round(m * 0.5, 2),
                      "role": sw.get("role", "director-requested exploration"), "rationale": sw.get("rationale", "")})

    raw_comp = _clamp_int(synth.get("director_compliance_score", 80))
    if 0 < raw_comp <= 5:
        raw_comp *= 20
    elif 5 < raw_comp <= 10:
        raw_comp *= 10

    raw_muts = synth.get("prompt_mutations") or {}
    clean_muts = {
        k: [t.strip() for t in (raw_muts.get(k) or [])
            if isinstance(t, str) and 2 <= len(t.strip()) <= 55
            and ".safetensors" not in t.lower() and "set_" not in t.lower()]
        for k in ("positive_additions", "negative_additions")
    }

    dossier = {
        "thinking_scratchpad": synth.get("thinking_scratchpad", ""),
        "biometric_scores": biometric_scores,
        "director_compliance_score": raw_comp,
        "contrastive_critique": synth.get("contrastive_critique") or {
            "chosen_strengths": "Synthesis model produced no valid critique; see per-image observations.",
            "rejected_defects": "n/a", "differential_summary": "n/a"},
        "visual_observations": observations,
        "prompt_mutations": clean_muts,
        "slider_adjustments": sliders,
        "lora_swaps": swaps,
        "winning_set_recommendation": synth.get("winning_set_recommendation") or set_ids[0],
        "causal_reasoning": synth.get("causal_reasoning") or "Synthesis model returned no valid reasoning.",
        "grounding": grounding,
        "per_image_analysis": analyses,
        "model_used": f"{vision_model} (vision) + {text_model} (synthesis)",
    }
    synth_log(f"SYNTHESIS DONE sliders={len(sliders)} swaps={len(swaps)} grounded={grounding['grounded']}")
    return dossier
