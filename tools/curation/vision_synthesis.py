"""
Grounded two-stage vision synthesis for the Vespera Curation Studio.

Stage 0 - Canary : proves the VLM really receives pixels (solid-colour test image).
Stage 1 - Per image : each crop (and downscaled full render for body tiers) is analysed in its own
                      call with a JSON *schema* (no answer-key adjectives to parrot) and a local
                      PIL p75 brightness cross-check.
Stage 2 - Synthesis : text-only model turns the set-attributed grounded findings, RPG tier
                      leaderboard, and director guidance into slider adjustments / LoRA swaps.
Stage 3 - Validation : strips self-swaps, no-op slider deltas, duplicates, pinned-LoRA violations,
                       and invalid negative prompt phrases; guarantees duplicate/losing sets
                       evolve cleanly when rankings indicate defects.

Everything is appended to data/synthesis.log.
"""

import copy
import io
import json
import re
import time
import base64
import urllib.request
import urllib.error
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

from PIL import Image

OLLAMA_URL = "http://127.0.0.1:11434"
BASE_DIR = Path(__file__).resolve().parents[2]
LOG_PATH = BASE_DIR / "data" / "synthesis.log"
MASTER_REFERENCE_PATH = BASE_DIR / "data" / "vespera_turnaround_reference.png"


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

# Stylized/fantasy LoRAs that corrupt photorealistic human portrait synthesis unless requested.
NON_PHOTOREAL_EXPERIMENTAL = {
    "Experimental-50s_Noir.safetensors",
    "Experimental-70s_Horror.safetensors",
    "Experimental-Abstract_Form.safetensors",
    "Experimental-Cosmic_Eclipse.safetensors",
    "Experimental-Cyborg.safetensors",
    "Experimental-Daniel_Hahn_Style.safetensors",
    "Experimental-Dark_Fantasy_Painting.safetensors",
    "Experimental-Frank_Frazetta.safetensors",
    "Experimental-Frazetta_Fantasy.safetensors",
    "Experimental-Gothic_Elegance.safetensors",
    "Experimental-Ink_Sketch.safetensors",
    "Experimental-Midjourney_Aesthetic.safetensors",
    "Experimental-Octane_3D.safetensors",
    "Experimental-VFX_Aura.safetensors",
}

NEGATIVE_BAD_PREFIXES = (
    "more ", "less ", "soft ", "softer ", "natural ", "subtle ", "better ",
    "thicker ", "enhanced ", "defined ", "refined ", "well-fitted", "well fitted",
    "balanced ", "consistent ", "healthy ", "avoid ", "prevent ", "maintain ",
    "check ", "keep ", "ensure ", "manage ", "control ", "adjust ", "steer ",
    "create ", "simple ", "use ", "add ", "increase ", "reduce ",
)

NEGATIVE_POSITIVE_PHRASES = {
    "soft lighting", "soft shadows", "natural facial features", "soft hair texture",
    "soft clothing drape", "thicker thighs", "slightly higher body volume",
    "thicker body", "enhanced body curves", "more defined facial features",
    "depth and dimensionality", "well-fitted clothing", "natural lighting",
    "natural skin texture", "natural skin tones", "realistic makeup",
    "realistic hair", "realistic clothing", "realistic body proportions",
    "cinematic lighting", "atmospheric lighting", "voluminous hair",
    "curly hair", "soft curls", "detailed facial features",
}


def synth_log(msg: str) -> None:
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass


def _extract_json_object(raw_text: str) -> dict:
    """Parses Ollama JSON output, recovering cleanly from leading text or minor truncation."""
    txt = (raw_text or "").strip()
    if not txt:
        return {}
    try:
        parsed = json.loads(txt)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        pass

    start = txt.find("{")
    if start < 0:
        return {}
    snippet = txt[start:]
    try:
        parsed = json.loads(snippet)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        pass

    # Attempt clean closure if num_predict truncated an open string/array/object.
    in_str = False
    escaped = False
    stack: List[str] = []
    for ch in snippet:
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_str:
            escaped = True
            continue
        if ch == '"':
            in_str = not in_str
        elif not in_str:
            if ch in "{[":
                stack.append(ch)
            elif ch == "}" and stack and stack[-1] == "{":
                stack.pop()
            elif ch == "]" and stack and stack[-1] == "[":
                stack.pop()

    repaired = snippet.rstrip(", \t\r\n")
    if in_str:
        repaired += '"'
    while stack:
        opener = stack.pop()
        repaired += "}" if opener == "{" else "]"
    try:
        parsed = json.loads(repaired)
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        return {}


def _ollama(model: str, prompt: str, schema: dict, images: Optional[List[str]] = None,
            timeout: float = 150.0, keep_alive: str = "2m", num_predict: int = 700,
            temperature: float = 0.15, num_ctx: int = 8192) -> dict:
    last_err: Optional[Exception] = None
    for attempt in (1, 2):
        payload = {
            "model": model,
            "prompt": prompt,
            "format": schema,
            "stream": False,
            "options": {
                "num_predict": num_predict,
                "temperature": temperature if attempt == 1 else 0.0,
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
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            parsed = _extract_json_object(raw.get("response", "{}"))
            if parsed:
                return parsed
            last_err = ValueError("Empty or unparseable JSON from Ollama")
        except Exception as e:
            last_err = e
    if last_err:
        raise last_err
    return {}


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
    """Uses 75th-percentile grayscale luminance so dark curls/jackets do not skew lit skin as 'dark'."""
    with Image.open(path) as im:
        hist = im.convert("L").histogram()
    total = sum(hist)
    if total <= 0:
        return "medium"
    target = int(total * 0.75)
    acc = 0
    p75 = 128
    for level, count in enumerate(hist):
        acc += count
        if acc >= target:
            p75 = level
            break
    return "dark" if p75 < 105 else "bright" if p75 > 195 else "medium"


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
        "makeup_intensity": {"type": "string", "enum": ["none_bare", "light_natural", "moderate", "heavy_smoky_or_bold"]},
        "apparent_age": {"type": "string", "enum": ["early_20s", "mid_to_late_20s", "early_30s", "mid_to_late_30s", "40s_plus"]},
        "plastic_or_waxy_skin": {"type": "boolean"},
        "parity_assessment": {"type": "string", "enum": ["EXCELLENT", "GOOD", "DRIFTING", "FAILED"]},
        "realism_assessment": {"type": "string", "enum": ["EXCELLENT", "GOOD", "DRIFTING", "FAILED"]},
        "rpg_tier": {"type": "string", "enum": ["A", "B", "C", "F"]},
        "defects": {"type": "array", "items": {"type": "string"}},
    }
    for d in FACE_DIMS:
        props[d] = {"type": "integer", "minimum": 1, "maximum": 100}
    if include_body:
        props["hourglass_silhouette"] = {"type": "integer", "minimum": 0, "maximum": 100}
        props["body_description"] = {"type": "string"}
        props["clothing_description"] = {"type": "string"}
        props["pose_description"] = {"type": "string"}
    props.update({
        "skin_description": {"type": "string"},
        "hair_description": {"type": "string"},
        "eye_description": {"type": "string"},
        "lighting_description": {"type": "string"},
        "verdict_rationale": {"type": "string"},
        "director_verification": {"type": "string"},
    })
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


# Neutral forensic prompt: intentionally avoids supplying target adjectives that small VLMs parrot verbatim.
FACE_PROMPT = (
    "You are a strict photographic quality-control and biometric inspector. "
    "Inspect Candidate Image 1 (face crop) and the Candidate Full Frame honestly against the Reference Board across two axes:\n\n"
    "1. IDENTITY PARITY vs Reference Board:\n"
    "   - Compare eye shape/color, brow/cheekbone/jaw maturity (target late-30s adult structure, NOT early-20s generic face), "
    "nose bridge, lip fullness, upper-left lip beauty mark, and curl definition.\n"
    "2. PHOTOREALISM & MAKEUP AUDIT:\n"
    "   - Skin: Check if genuine micro-pores and subtle texture exist, or if forehead/cheeks look airbrushed, waxy, CGI-smooth, orange, or over-bronzed.\n"
    "   - Makeup: Rate makeup_intensity honestly (none_bare / light_natural / moderate / heavy_smoky_or_bold) — flag dark smoky eyeshadow, heavy liner, rosy blush, or bold lipstick if present.\n"
    "   - Lighting: Classify Candidate Image 1's brightness (dark/medium/bright), noting harsh shadows or clipped highlights if present.\n\n"
    "CLASSIFY INTO EXACT RPG TIER:\n"
    "- A: Matches Reference identity tightly AND looks like an unretouched 35mm photograph.\n"
    "- B: Photographic skin/lighting looks real, but facial structure, age, eyes, or proportions drifted from Reference.\n"
    "- C: Recognizable likeness, but skin/lighting looks waxy, airbrushed, oversaturated, over-bronzed, or overly made-up.\n"
    "- F: Both likeness and photographic realism failed, or visible diffusion artifacts.\n\n"
    "Keep each description to 1 short factual sentence of what is actually visible (never copy template wording). "
    "Estimate the candidate's apparent_age bracket honestly. "
    "List up to 5 specific visual defects as descriptive adjective+feature phrases (NEVER bare nouns like 'forehead' or 'cheeks'; use [] if flawless). "
    "Score eye_geometry, dermal_pore_acutance, lip_and_expression, bone_structure, hair_fidelity, and skin_undertones from 1 to 100 honestly."
)

BODY_PROMPT = (
    "You are inspecting ONE full render. Look only at this image. Describe the body shape, the clothing and the pose "
    "literally in one short sentence each. Score hourglass_silhouette 0-100 (waist-to-hip definition, natural soft-tissue realism). "
    "List visible defects or an empty list."
)


def _role_inspection_directive(role: str, rpg_tier: str) -> str:
    tier_u = (rpg_tier or "").upper()
    if role == "rejected" or tier_u in ("C", "F"):
        return (
            f"\n\nHUMAN DIRECTOR RANKING: REJECTED (Tier {tier_u or 'C/F'}).\n"
            "This render FAILED the human Director's inspection. Do NOT output 95-100 scores or empty defects=[]. "
            "Inspect Candidate Image 1 carefully against the Reference Board and list the concrete visible flaws "
            "(skin smoothing/waxiness, makeup excess, color cast, age mismatch, lighting defects, or diffusion artifacts)."
        )
    if role == "middle" or tier_u == "B":
        return (
            "\n\nHUMAN DIRECTOR RANKING: BORDERLINE (Tier B).\n"
            "This render was almost acceptable, but missed S/A. Identify the specific visual gap holding it back "
            "(subtle likeness drift, younger appearance, makeup heaviness, slightly smooth skin, or body proportion miss) "
            "and reflect it in your scores and defects."
        )
    return (
        f"\n\nHUMAN DIRECTOR RANKING: CHOSEN CHAMPION (Tier {tier_u or 'S/A'}).\n"
        "The human Director verified this as a top keeper. Classify rpg_tier as A (or B if minor drift remains), "
        "and describe the exact optical, pore, lighting, and likeness traits that succeeded."
    )


def analyze_images(items: List[dict], role: str, crops_dir: Path, vault_crops_dir: Path,
                   workspace_dir: Path, vision_model: str, active_tier: str,
                   is_final_batch: bool = False,
                   progress_cb: Optional[Callable[[str], None]] = None,
                   progress_offset: int = 0,
                   progress_total: int = 0) -> List[dict]:
    results = []
    total_items = len(items)
    denom = progress_total or total_items
    for idx, item in enumerate(items):
        if progress_cb and denom > 0:
            progress_cb(f"Stage 1: Multimodal Vision Analysis ({progress_offset + idx + 1}/{denom} - {role})")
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
            "set_id": item.get("set_id") or "default",
            "active_lora_stack": item.get("active_lora_stack") or [],
            "crop_filename": cp.name if (cp and cp.exists()) else cfname,
            "filename": full_fname,
            "director_note": director_note,
            "face": None,
            "body": None,
            "brightness_match": None,
        }

        # Put Candidate Face Crop FIRST (Image 1) so small VLMs attend directly to candidate pixels.
        images = []
        cand_crop_idx = 1 if (cp and cp.exists()) else None
        if cp and cp.exists():
            images.append(_b64_file(cp))
        cand_full_idx = (len(images) + 1) if (full and full.exists()) else None
        if full and full.exists():
            images.append(_b64_file(full, max_side=768))
        has_ref = MASTER_REFERENCE_PATH.exists()
        ref_idx = (len(images) + 1) if has_ref else None
        if has_ref:
            images.append(_b64_file(MASTER_REFERENCE_PATH, max_side=768))

        include_body = (active_tier != "T1")
        if images:
            try:
                prompt = FACE_PROMPT
                input_lines = ["SUPPLIED IMAGES:"]
                if cand_crop_idx:
                    input_lines.append(f"- Image {cand_crop_idx}: CANDIDATE FACE CROP (inspect pores, makeup, age, and brightness here).")
                if cand_full_idx:
                    input_lines.append(f"- Image {cand_full_idx}: CANDIDATE FULL FRAME (full composition, clothing, posture, lighting).")
                if ref_idx:
                    input_lines.append(f"- Image {ref_idx}: CANONICAL 6-PANEL REFERENCE BOARD (target Vespera facial structure and 24/38 hourglass body).")
                prompt = "\n".join(input_lines) + "\n\n" + prompt
                if include_body:
                    body_img = cand_full_idx or cand_crop_idx or 1
                    prompt += (
                        "\n\nHOLISTIC BODY & SILHOUETTE EVALUATION (NON-T1 TIER):\n"
                        f"Inspect Candidate Image {body_img} for full body anatomy: "
                        "describe body_description, clothing_description, pose_description, and score hourglass_silhouette (0-100)."
                    )
                prompt += _role_inspection_directive(role, str(item.get("rpg_tier") or ""))
                if director_note:
                    prompt += (
                        f"\n\nDIRECTOR CRITIQUE (INFALLIBLE GROUND TRUTH): '{director_note}'\n"
                        "In 'director_verification', state the exact visible pixel evidence confirming this critique."
                    )
                else:
                    prompt += "\n\nNo specific director critique provided for this image (output 'N/A' in 'director_verification')."

                face = _ollama(vision_model, prompt, _face_schema(include_body=include_body),
                               images=images, num_predict=950 if include_body else 800, keep_alive=keep_alive)
                if not isinstance(face.get("defects"), list):
                    face["defects"] = []
                else:
                    bare_nouns = {"forehead", "cheeks", "cheek", "eyelid", "eyelids", "nose", "nose bridge",
                                  "lips", "lip", "lip fullness", "chin", "jaw", "hair", "skin", "eyes"}
                    face["defects"] = [
                        str(d).strip() for d in face["defects"]
                        if str(d).strip() and str(d).strip().lower() not in bare_nouns
                    ][:5]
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
                        "defects": [],
                    }

                synth_log(
                    f"IMG {role} set={rec['set_id']} slot={rec['slot_id']} tier={rec['rpg_tier']} file={rec['crop_filename']} "
                    f"note='{director_note}' verification='{face.get('director_verification')}' "
                    f"claimed_brightness={face.get('brightness')} measured={measured} "
                    f"makeup={face.get('makeup_intensity')} age='{face.get('apparent_age')}' "
                    f"plastic={face.get('plastic_or_waxy_skin')} defects={face.get('defects')}"
                    + (f" hourglass={rec['body'].get('hourglass_silhouette')}" if rec["body"] else "")
                )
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
    """Biometric scores = mean of the model's per-image scores over the CHOSEN (S/A) champions,
    falling back to middle (B) or all analysed images only when no S/A champions are present."""
    chosen = [a for a in analyses if a["role"] == "chosen" and a.get("face")]
    target_role = "chosen"
    if not chosen:
        chosen = [a for a in analyses if a["role"] == "middle" and a.get("face")]
        target_role = "middle"
    if not chosen:
        chosen = [a for a in analyses if a.get("face")]
        target_role = None
    scores = {d: round(_mean([_clamp_int(a["face"].get(d)) for a in chosen])) for d in FACE_DIMS}
    body_vals = [_clamp_int(a["body"].get("hourglass_silhouette")) for a in analyses
                 if (target_role is None or a["role"] == target_role) and a.get("body")]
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
        set_id = a.get("set_id") or "default"

        tier_tag = f"user_tier={a.get('rpg_tier') or '?'}"
        if vlm_tier:
            tier_tag += f" | vlm_eval=Tier_{vlm_tier}(parity={vlm_parity}, realism={vlm_realism})"
        tag = f"Slot #{a['slot_id']} [set={set_id}] ({a['role']}, {tier_tag})"

        parts = []
        if d_note:
            parts.append(f"DIRECTOR CRITIQUE: '{d_note}'")
            if vlm_verify and str(vlm_verify).upper() != "N/A":
                parts.append(f"VLM PIXEL EVIDENCE: '{vlm_verify}'")
        if f:
            if f.get("apparent_age"):
                parts.append(f"age={f.get('apparent_age')}")
            if f.get("makeup_intensity"):
                parts.append(f"makeup={f.get('makeup_intensity')}")
            parts.append(f"skin: {f.get('skin_description')}")
            parts.append(f"hair: {f.get('hair_description')}")
            if f.get("plastic_or_waxy_skin"):
                parts.append("PLASTIC/WAXY TEXTURE DETECTED")
            weak = sorted(((d, _clamp_int(f.get(d))) for d in FACE_DIMS if f.get(d) is not None), key=lambda x: x[1])
            low_dims = [f"{d}:{v}" for d, v in weak[:2] if v < 90]
            if low_dims:
                parts.append("weakest_axes=" + ",".join(low_dims))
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


def _clean_char_preferences(char_sheet: dict) -> Tuple[List[str], List[str]]:
    """Returns deduplicated (likes, dislikes), separating misfiled 'Dislike:' strings out of likes."""
    raw_likes = char_sheet.get("director_likes") or []
    raw_dislikes = char_sheet.get("director_dislikes") or []
    likes: List[str] = []
    dislikes: List[str] = []

    def _add_unique(bucket: List[str], item: str) -> None:
        cleaned = re.sub(r"\s+", " ", str(item or "")).strip()
        if not cleaned or len(cleaned) < 3:
            return
        if cleaned.lower() not in {x.lower() for x in bucket}:
            bucket.append(cleaned)

    for entry in raw_likes:
        s = str(entry or "").strip()
        if re.search(r"\bdislike\s*:", s, flags=re.I):
            cleaned = re.sub(r"^.*?\bdislike\s*:\s*", "", s, flags=re.I).strip()
            _add_unique(dislikes, cleaned)
        else:
            _add_unique(likes, s)

    for entry in raw_dislikes:
        _add_unique(dislikes, str(entry or ""))

    return likes[-8:], dislikes[-12:]


def _filter_synthesis_catalog(catalog: Dict[str, List[str]], director_guidance: str,
                              phase1_mode: bool = True) -> Dict[str, List[str]]:
    """Keeps Stage 2 swaps grounded in photorealistic ZIT helpers unless stylized LoRAs are requested."""
    g_low = (director_guidance or "").lower()
    allowed_cats = {"Experimental", "Detailer", "Skin", "Realism", "Photo", "Lighting", "Body", "XXX"}
    if not phase1_mode:
        allowed_cats.add("Master")

    filtered: Dict[str, List[str]] = {}
    for cat, names in catalog.items():
        if cat not in allowed_cats or not names:
            continue
        kept = []
        for n in names:
            stem_low = Path(n).stem.lower()
            if n in NON_PHOTOREAL_EXPERIMENTAL and stem_low not in g_low and not any(tok in g_low for tok in stem_low.split("-")[-1].split("_") if len(tok) >= 4):
                continue
            if n == "Detailer-Smoky_Eyeliner.safetensors" and "smoky" not in g_low and "eyeliner" not in g_low:
                continue
            kept.append(n)
        if kept:
            filtered[cat] = kept
    return filtered


def _stack_signature(loras: List[dict]) -> Tuple[Tuple[str, float], ...]:
    items = []
    for l in loras or []:
        if not l.get("enabled", True) or not l.get("lora"):
            continue
        items.append((l["lora"], round(float(l.get("strength_model", 0.0)), 2)))
    return tuple(sorted(items))


def _build_set_diagnostics(analyses: List[dict], sets: Dict[str, dict]) -> Tuple[str, List[Tuple[str, str]], Dict[str, dict]]:
    """Summarizes per-set performance, defect profiles, and duplicate sets for Stage 2 & fallback logic."""
    tier_weights = {"S": 4.0, "A": 3.0, "B": 2.0, "C": 1.0, "F": 0.0}
    per_set: Dict[str, dict] = {}
    for sid, sdata in sets.items():
        per_set[sid] = {
            "tiers": {"S": 0, "A": 0, "B": 0, "C": 0, "F": 0},
            "scores": [],
            "plastic": 0,
            "heavy_makeup": 0,
            "defects": [],
            "loras": [f"{l.get('lora')}@{round(float(l.get('strength_model', 0)), 2)}" for l in sdata.get("loras", [])],
        }

    for a in analyses:
        sid = a.get("set_id")
        if sid not in per_set:
            continue
        info = per_set[sid]
        t = (a.get("rpg_tier") or "").upper()
        if t in tier_weights:
            info["tiers"][t] += 1
            info["scores"].append(tier_weights[t])
        f = a.get("face") or {}
        if f.get("plastic_or_waxy_skin"):
            info["plastic"] += 1
        if f.get("makeup_intensity") == "heavy_smoky_or_bold":
            info["heavy_makeup"] += 1
        for d in f.get("defects") or []:
            ds = str(d).strip()
            if ds and ds not in info["defects"]:
                info["defects"].append(ds)

    sig_map: Dict[Tuple[Tuple[str, float], ...], str] = {}
    duplicates: List[Tuple[str, str]] = []
    lines = []
    for sid, sdata in sets.items():
        sig = _stack_signature(sdata.get("loras", []))
        if sig in sig_map:
            duplicates.append((sig_map[sig], sid))
        else:
            sig_map[sig] = sid
        info = per_set[sid]
        avg_f = round(sum(info["scores"]) / len(info["scores"]), 2) if info["scores"] else 0.0
        info["fitness"] = avg_f
        tc = info["tiers"]
        def_str = ", ".join(info["defects"][:5]) if info["defects"] else "none logged"
        lines.append(
            f"- {sid}: fitness={avg_f}/4.0 [S:{tc['S']} A:{tc['A']} B:{tc['B']} C:{tc['C']} F:{tc['F']}] | "
            f"plastic_flags={info['plastic']} heavy_makeup={info['heavy_makeup']} | "
            f"loras={info['loras']} | observed_defects=[{def_str}]"
        )
    if duplicates:
        dup_txt = ", ".join(f"{a} == {b}" for a, b in duplicates)
        lines.append(f"ALERT - IDENTICAL DUPLICATE SETS DETECTED: {dup_txt}. Differentiate the duplicate set(s) so exploration is not wasted!")
    return "\n".join(lines), duplicates, per_set


def _is_valid_negative_tag(tag: str) -> bool:
    """Rejects positive aesthetic wishes and prose instructions from entering negative prompts."""
    if not isinstance(tag, str):
        return False
    t = re.sub(r"\s+", " ", tag).strip(" ,.;:-")
    if len(t) < 2 or len(t) > 50:
        return False
    tl = t.lower()
    if ".safetensors" in tl or "set_" in tl or "slot" in tl or "lora" in tl:
        return False
    if tl in NEGATIVE_POSITIVE_PHRASES:
        return False
    if tl.startswith(NEGATIVE_BAD_PREFIXES):
        return False
    if re.search(r"\b(maintain|avoid|prevent|ensure|check|keep|adjust|refine|steer|towards|consistent)\b", tl):
        return False
    return True


def _resolve_set_lora(target_name: str, set_loras: List[dict]) -> Optional[dict]:
    if not target_name:
        return None
    t_low = target_name.strip().lower()
    t_stem = Path(t_low).stem
    for l in set_loras:
        ln = (l.get("lora") or "").lower()
        if ln == t_low or Path(ln).stem == t_stem:
            return l
    return next((l for l in set_loras if t_low in (l.get("lora") or "").lower() or (l.get("lora") or "").lower() in t_low), None)


def _ensure_ranking_driven_evolution(
    sets: Dict[str, dict],
    per_set: Dict[str, dict],
    duplicates: List[Tuple[str, str]],
    sliders: List[dict],
    swaps: List[dict],
    allowed_catalog: Dict[str, List[str]],
    all_allowed: Set[str],
    pinned_loras: Set[str],
    banned_loras: Set[str],
    body_mentioned: bool,
    mutation_mode: str,
) -> None:
    """Guarantees identical sets diverge and underperforming sets (C/F/B failures) test real alternatives."""
    if mutation_mode == "micro" or not sets:
        return

    # Simulate post-Stage-3 stacks to see if sets are still identical or untouched.
    sim = copy.deepcopy(sets)
    for adj in sliders:
        for l in sim.get(adj["set"], {}).get("loras", []):
            if l.get("lora") == adj["lora"]:
                l["strength_model"] = adj["new_strength"]
                l["strength_clip"] = round(adj["new_strength"] * 0.5, 2)
    for sw in swaps:
        cur = sim.get(sw["set"], {}).get("loras", [])
        old_l = sw.get("old_lora", "")
        replaced = False
        for l in cur:
            if l.get("lora") == old_l and l.get("lora") not in pinned_loras:
                l["lora"] = sw["new_lora"]
                l["strength_model"] = sw["strength_model"]
                l["strength_clip"] = sw["strength_clip"]
                replaced = True
                break
        if not replaced and len(cur) < 4:
            cur.append({"lora": sw["new_lora"], "strength_model": sw["strength_model"], "strength_clip": sw["strength_clip"], "enabled": True})

    # Identify winning set (highest fitness, tie-break most S/A)
    ranked_sets = sorted(
        sets.keys(),
        key=lambda sid: (
            per_set.get(sid, {}).get("fitness", 0.0),
            per_set.get(sid, {}).get("tiers", {}).get("S", 0) + per_set.get(sid, {}).get("tiers", {}).get("A", 0),
            -(per_set.get(sid, {}).get("tiers", {}).get("C", 0) + per_set.get(sid, {}).get("tiers", {}).get("F", 0)),
        ),
        reverse=True,
    )
    winner_sid = ranked_sets[0] if ranked_sets else None

    already_changed_sets = {adj["set"] for adj in sliders} | {sw["set"] for sw in swaps}
    used_across_sets = {l.get("lora") for s in sim.values() for l in s.get("loras", []) if l.get("lora")}

    def _pick_replacement_candidate(cur_loras: List[dict], c_fail: int, f_fail: int, b_fail: int) -> Tuple[Optional[dict], Optional[str], str]:
        cur_names = {l.get("lora") for l in cur_loras}
        # Pick which category best addresses the failure profile
        if c_fail > 0 or f_fail > 0:
            pref_cats = ["Realism", "Skin", "Photo", "Lighting"]
            reason = f"C/F realism/failure drift ({c_fail}C/{f_fail}F)"
        elif b_fail > 0:
            pref_cats = ["Detailer", "Realism", "Photo"]
            reason = f"B-tier parity drift ({b_fail}B)"
        else:
            pref_cats = ["Realism", "Photo", "Skin", "Detailer", "Lighting"]
            reason = "duplicate set differentiation"

        # Prefer replacing a non-pinned, non-Body_* helper from the matching or secondary slot.
        replaceable = [
            l for l in reversed(cur_loras)
            if l.get("lora") not in pinned_loras and not l.get("lora", "").startswith(("Body_", "Body-"))
        ]
        target_old = replaceable[0] if replaceable else None

        for cat in pref_cats:
            for cand in allowed_catalog.get(cat, []):
                if cand in cur_names or cand in banned_loras or cand not in all_allowed:
                    continue
                if cand not in used_across_sets:
                    return target_old, cand, reason
        for cat in pref_cats:
            for cand in allowed_catalog.get(cat, []):
                if cand in cur_names or cand in banned_loras or cand not in all_allowed:
                    continue
                return target_old, cand, reason
        return None, None, reason

    # 1. Break any remaining identical sets (leave winner_sid untouched if it's part of a pair)
    seen_sigs: Dict[Tuple[Tuple[str, float], ...], str] = {}
    sets_to_evolve: List[Tuple[str, str]] = []
    for sid in ranked_sets:
        sig = _stack_signature(sim.get(sid, {}).get("loras", []))
        if sig in seen_sigs:
            sets_to_evolve.append((sid, f"Identical to {seen_sigs[sig]}"))
        else:
            seen_sigs[sig] = sid

    # 2. Ensure any losing set with C/F failures or low fitness that got 0 changes still adapts
    for sid in ranked_sets[1:]:
        if sid in already_changed_sets or any(x[0] == sid for x in sets_to_evolve):
            continue
        tc = per_set.get(sid, {}).get("tiers", {})
        if (tc.get("C", 0) + tc.get("F", 0) + tc.get("B", 0)) > 0:
            sets_to_evolve.append((sid, "Underperforming vs winning set"))

    for sid, why in sets_to_evolve:
        cur_loras = sim.get(sid, {}).get("loras", [])
        tc = per_set.get(sid, {}).get("tiers", {})
        c_fail, f_fail, b_fail = tc.get("C", 0), tc.get("F", 0), tc.get("B", 0)

        # If stack has < 4 LoRAs and C/B issues, try adding or swapping an unused helper
        old_entry, new_lora, axis_reason = _pick_replacement_candidate(cur_loras, c_fail, f_fail, b_fail)
        if new_lora and (len(cur_loras) < 4 or old_entry is not None):
            strength = 0.25 if new_lora.startswith(("Realism-", "Skin-", "Photo-")) else 0.18
            old_name = old_entry["lora"] if (old_entry and len(cur_loras) >= 4) else ""
            swaps.append({
                "set": sid,
                "action": "SWAP" if old_name else "ADD",
                "old_lora": old_name,
                "new_lora": new_lora,
                "strength_model": strength,
                "strength_clip": round(strength * 0.5, 2),
                "role": f"ranking-driven {axis_reason}",
                "rationale": f"Auto-evolved {sid} ({why}; {axis_reason}) to test {Path(new_lora).stem} against winning {winner_sid}.",
            })
            used_across_sets.add(new_lora)
            if old_name:
                for l in cur_loras:
                    if l.get("lora") == old_name:
                        l["lora"] = new_lora
                        l["strength_model"] = strength
                        break
            else:
                cur_loras.append({"lora": new_lora, "strength_model": strength, "strength_clip": round(strength * 0.5, 2), "enabled": True})
            synth_log(f"AUTO-EVOLVE swap on {sid}: {old_name or '(add)'} -> {new_lora}@{strength} ({why})")
            continue

        # Fallback to meaningful slider shift on an unpinned Skin/Realism/Age LoRA
        for l in cur_loras:
            ln = l.get("lora", "")
            if ln in pinned_loras:
                continue
            if ln.startswith(("Body_", "Body-")) and "age" not in ln.lower() and not body_mentioned:
                continue
            old_s = round(float(l.get("strength_model", 0.25)), 2)
            delta = 0.06 if (c_fail > 0 and "antiplastic" in ln.lower() and old_s < 0.36) else (-0.06 if old_s >= 0.28 else 0.06)
            new_s = round(max(0.10, min(0.45, old_s + delta)), 2)
            if abs(new_s - old_s) >= 0.02:
                sliders.append({
                    "set": sid,
                    "lora": ln,
                    "old_strength": old_s,
                    "new_strength": new_s,
                    "action": "BOOST" if new_s > old_s else "REDUCE",
                    "rationale": f"Auto-calibrated {sid} ({why}; {axis_reason}) to break tie and test weight sensitivity.",
                })
                l["strength_model"] = new_s
                synth_log(f"AUTO-EVOLVE slider on {sid}: {ln} {old_s} -> {new_s} ({why})")
                break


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
                  items_middle: Optional[List[dict]] = None,
                  pinned_loras: Optional[Set[str]] = None,
                  banned_loras: Optional[Set[str]] = None,
                  mutation_mode: str = "balanced",
                  phase1_mode: bool = True,
                  progress_cb: Optional[Callable[[str], None]] = None) -> dict:
    items_middle = items_middle or []
    pinned_set = set(pinned_loras or set())
    banned_set = set(banned_loras or set())
    synth_log("=" * 70)
    synth_log(f"SYNTHESIS START tier={active_tier} vision={vision_model} text={text_model} mode={mutation_mode} "
              f"counts(chosen={len(items_top)}, middle={len(items_middle)}, rejected={len(items_bottom)})")
    synth_log(f"DIRECTOR GUIDANCE RECEIVED: {director_guidance!r}")

    if progress_cb:
        progress_cb("Stage 0: Canary Verification")

    if not canary_check(vision_model):
        synth_log("ABORT: canary failed - vision model is not receiving/reading pixels")
        raise RuntimeError(
            f"Vision model '{vision_model}' failed the image canary test (cannot identify solid colours). "
            "Images are not reaching the model - refusing to run a blind synthesis.")

    total_images = len(items_top) + len(items_middle) + len(items_bottom)
    if progress_cb:
        progress_cb(f"Stage 1: Multimodal Vision Analysis (0/{total_images})")

    analyses: List[dict] = []
    offset = 0
    if items_top:
        analyses += analyze_images(
            items_top, "chosen", crops_dir, vault_crops_dir, workspace_dir,
            vision_model, active_tier, is_final_batch=(not items_middle and not items_bottom),
            progress_cb=progress_cb, progress_offset=offset, progress_total=total_images
        )
        offset += len(items_top)
    if items_middle:
        analyses += analyze_images(
            items_middle, "middle", crops_dir, vault_crops_dir, workspace_dir,
            vision_model, active_tier, is_final_batch=(not items_bottom),
            progress_cb=progress_cb, progress_offset=offset, progress_total=total_images
        )
        offset += len(items_middle)
    if items_bottom:
        analyses += analyze_images(
            items_bottom, "rejected", crops_dir, vault_crops_dir, workspace_dir,
            vision_model, active_tier, is_final_batch=True,
            progress_cb=progress_cb, progress_offset=offset, progress_total=total_images
        )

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

    set_diag_text, duplicates, per_set = _build_set_diagnostics(analyses, sets)
    clean_likes, clean_dislikes = _clean_char_preferences(char_sheet)
    filtered_catalog = _filter_synthesis_catalog(catalog, director_guidance, phase1_mode=phase1_mode)
    cat_lines = [f"- {c}: {', '.join(v[:25])}" for c, v in filtered_catalog.items() if v]

    prompt = f"""You are the LoRA synthesis architect for a photoreal character dataset (tier {active_tier}, mode={mutation_mode}).

SET FITNESS & DEFECT ATTRIBUTION (CRITICAL — connect rankings directly to sets):
{set_diag_text}

SET FITNESS LEADERBOARD:
{leaderboard_text or 'n/a'}

GROUNDED PER-IMAGE FINDINGS (each tagged with [set=...] and human user_tier=S/A/B/C/F):
{chr(10).join(observations)}

MEAN BIOMETRIC SCORES OF CHOSEN CHAMPIONS: {json.dumps(biometric_scores)}
DIRECTOR LIKES: {json.dumps(clean_likes)}
DIRECTOR DISLIKES: {json.dumps(clean_dislikes)}
PINNED UNTOUCHABLE LORAS: {json.dumps(sorted(pinned_set))}

CURRENT DIRECTOR GUIDANCE (highest priority, address every line):
{director_guidance.strip() or '(none given)'}

CURRENT SETS AND SLIDERS:
{json.dumps(sets_summary, indent=1)}

AVAILABLE PHOTOREAL LORAS BY CATEGORY (new_lora MUST be copied verbatim from this list):
{chr(10).join(cat_lines)}

SYNTHESIS & EVOLUTION RULES (STRICT):
1. ATTRIBUTION FIRST: Compare the highest-fitness set against lower-fitness sets with C/F/B renders.
   - Protect the winning set when it has zero C/F failures (only small +/-0.03..0.06 slider refinements if needed, or leave it untouched).
   - Actively evolve UNDERPERFORMING sets (C/F heavy or lowest fitness) and ANY DUPLICATE SETS so each set tests a distinct, meaningful hypothesis.
2. SLIDER ADJUSTMENTS:
   - ONLY emit a slider adjustment if you ACTUALLY change strength_model by >= 0.03 (NEVER set new_strength == old_strength!).
   - NEVER emit duplicate (set, lora) entries.
   - Only reference LoRAs that ACTUALLY exist in that target set.
   - NEVER adjust pinned LoRAs, and NEVER touch Body_* anatomy sliders (bust/hips/thighs/voluptuous) unless body/proportions are mentioned in guidance (Body-Age_Slider IS allowed for facial maturity ~0.20-0.30).
3. LORA SWAPS:
   - Use lora_swaps ONLY to replace a LoRA with a DIFFERENT new_lora from AVAILABLE PHOTOREAL LORAS BY CATEGORY (NEVER set old_lora == new_lora, and NEVER pick a LoRA already active in that set!).
   - Keep <= 4 helper LoRAs per set and total stack weight <= 2.0.
   - Tier C (waxy/plastic/oversaturated) -> boost/swap in Skin-AntiPlastic_Analog, Skin-ACS_Natural_Dermis, Realism-Jibs_Natural, Realism-Zeta_Raw_Sensor, Photo-Raw_Realism, or softer Lighting-*.
   - Tier B (likeness/age drift) -> tune Body-Age_Slider or swap/add Detailer-Fine_Details / Detailer-Eye_MicroDetail / Realism-*.
   - Heavy smoky eye makeup / bold dark lipstick / orange cast -> avoid dark/moody color-heavy LoRAs; emit concise defect tags in negative_additions.
4. PROMPT MUTATIONS:
   - positive_additions: 2-5 word positive visual traits (max 3 items).
   - negative_additions: strictly 2-4 word UNDESIRED DEFECTS ONLY (e.g. "waxy skin sheen", "heavy smoky eyeliner", "dark plum lipstick", "oversaturated orange skin"). NEVER put positive wishes like "soft lighting" or instructions like "avoid..." in negative_additions!
5. Keep thinking_scratchpad and rationales concise."""

    if progress_cb:
        progress_cb(f"Stage 2: Hermes Reasoning & Recipe Synthesis ({text_model})")

    synth: dict = {}
    for attempt in (1, 2):
        try:
            synth = _ollama(text_model, prompt, _synthesis_schema(set_ids), timeout=180.0,
                            num_predict=1800, temperature=0.2 if attempt == 1 else 0.4, keep_alive="0")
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

    all_catalog = {f for v in filtered_catalog.values() for f in v}
    sliders: List[dict] = []
    swaps: List[dict] = []
    seen_sliders: Set[Tuple[str, str]] = set()
    seen_swap_targets: Set[Tuple[str, str]] = set()
    seen_swap_olds: Set[Tuple[str, str]] = set()

    expanded_body_terms = r"\b(body|pawg|waist|hip|hips|thigh|thighs|bust|breast|breasts|ass|butt|figure|curves|silhouette|anatomy|proportions|weight)\b"
    body_mentioned = bool(re.search(expanded_body_terms, director_guidance.lower()))
    max_delta = 0.08 if mutation_mode == "micro" else (0.15 if mutation_mode == "balanced" else 0.45)

    for adj in synth.get("slider_adjustments", []) or []:
        sid = adj.get("set")
        if sid not in sets:
            synth_log(f"DROP slider (unknown set): {adj}")
            continue
        target = _resolve_set_lora(adj.get("lora", ""), sets[sid].get("loras", []))
        if not target:
            synth_log(f"DROP slider (lora not in set): {adj}")
            continue

        lora_name = target["lora"]
        if lora_name in pinned_set:
            synth_log(f"DROP slider (pinned LoRA): {adj}")
            continue

        target_name_lower = lora_name.lower()
        is_age_slider = "age" in target_name_lower
        is_body_anatomy = target_name_lower.startswith(("body_", "body-")) and not is_age_slider
        if is_body_anatomy and not body_mentioned:
            synth_log(f"DROP slider (Body_* anatomy protected unless body mentioned): {adj}")
            continue

        old_s = round(float(target.get("strength_model", 0)), 2)
        try:
            raw_new = float(adj.get("new_strength", old_s))
        except (TypeError, ValueError):
            continue
        clamped = max(old_s - max_delta, min(old_s + max_delta, raw_new))
        new_s = round(max(0.05, min(0.85, clamped)), 2)

        if abs(new_s - old_s) < 0.01:
            synth_log(f"DROP slider (no-op delta {old_s}->{new_s}): {adj}")
            continue

        dedup_key = (sid, lora_name)
        if dedup_key in seen_sliders:
            synth_log(f"DROP slider (duplicate for {dedup_key}): {adj}")
            continue
        seen_sliders.add(dedup_key)

        sliders.append({
            "set": sid,
            "lora": lora_name,
            "old_strength": old_s,
            "new_strength": new_s,
            "action": "BOOST" if new_s > old_s else "REDUCE",
            "rationale": adj.get("rationale", ""),
        })

    if mutation_mode != "micro":
        global_swap_new: Set[str] = set()
        for sw in synth.get("lora_swaps", []) or []:
            sid = sw.get("set")
            if sid not in sets:
                synth_log(f"DROP swap (unknown set): {sw}")
                continue
            nl = (sw.get("new_lora") or "").strip()
            if nl not in all_catalog or nl in banned_set:
                synth_log(f"DROP swap (new_lora not in allowed catalog or banned): {sw}")
                continue

            cur_set_loras = sets[sid].get("loras", [])
            cur_names = {l.get("lora") for l in cur_set_loras if l.get("lora")}
            old_entry = _resolve_set_lora(sw.get("old_lora", ""), cur_set_loras)
            old_resolved = old_entry["lora"] if old_entry else (sw.get("old_lora") or "").strip()

            if old_resolved and old_resolved.lower() == nl.lower():
                synth_log(f"DROP swap (self-swap old_lora == new_lora): {sw}")
                continue
            if nl in cur_names:
                synth_log(f"DROP swap (new_lora already active in {sid}): {sw}")
                continue
            if old_resolved in pinned_set:
                synth_log(f"DROP swap (old_lora is pinned in {sid}): {sw}")
                continue
            if old_resolved.lower().startswith(("body_", "body-")) and "age" not in old_resolved.lower() and not body_mentioned:
                synth_log(f"DROP swap (Body_* anatomy protected unless body mentioned): {sw}")
                continue
            if (sid, nl) in seen_swap_targets or (old_resolved and (sid, old_resolved) in seen_swap_olds):
                synth_log(f"DROP swap (duplicate swap for {sid}): {sw}")
                continue
            if nl in global_swap_new and len(sets) > 1:
                nl_cat = next((c for c, names in filtered_catalog.items() if nl in names), None)
                alt_pools = ([filtered_catalog[nl_cat]] if nl_cat else []) + [
                    filtered_catalog.get(c, []) for c in ("Realism", "Skin", "Photo", "Detailer", "Lighting") if c != nl_cat
                ]
                alt_nl = next(
                    (cand for pool in alt_pools for cand in pool
                     if cand not in cur_names and cand not in banned_set and cand not in global_swap_new),
                    None,
                )
                if not alt_nl:
                    synth_log(f"DROP swap (cross-set duplicate new_lora={nl} for {sid}, no distinct alternative)")
                    continue
                synth_log(f"DIVERSIFY swap ({sid}): {nl} already picked for another set -> using {alt_nl}")
                nl = alt_nl

            seen_swap_targets.add((sid, nl))
            global_swap_new.add(nl)
            if old_resolved:
                seen_swap_olds.add((sid, old_resolved))

            try:
                m = max(0.15, min(0.35, float(sw.get("strength_model", 0.25))))
            except (TypeError, ValueError):
                m = 0.25
            swaps.append({
                "set": sid,
                "action": "SWAP" if old_resolved in cur_names else "ADD",
                "old_lora": old_resolved if old_resolved in cur_names else "",
                "new_lora": nl,
                "strength_model": round(m, 2),
                "strength_clip": round(m * 0.5, 2),
                "role": sw.get("role", "director-requested exploration"),
                "rationale": sw.get("rationale", ""),
            })
    elif synth.get("lora_swaps"):
        synth_log("DROP all lora_swaps (mutation_mode=micro)")

    # Prune contradictory slider adjustments targeting a LoRA that is already being swapped out
    swapped_out = {(sw["set"], sw["old_lora"]) for sw in swaps if sw.get("old_lora")}
    if swapped_out:
        kept_sliders = []
        for sl in sliders:
            if (sl["set"], sl["lora"]) in swapped_out:
                synth_log(f"DROP slider (superseded by swap on same LoRA): {sl}")
            else:
                kept_sliders.append(sl)
        sliders = kept_sliders

    # Guarantee rankings & duplicate sets drive real evolutionary adjustments
    _ensure_ranking_driven_evolution(
        sets=sets,
        per_set=per_set,
        duplicates=duplicates,
        sliders=sliders,
        swaps=swaps,
        allowed_catalog=filtered_catalog,
        all_allowed=all_catalog,
        pinned_loras=pinned_set,
        banned_loras=banned_set,
        body_mentioned=body_mentioned,
        mutation_mode=mutation_mode,
    )

    raw_comp = _clamp_int(synth.get("director_compliance_score", 80))
    if 0 < raw_comp <= 5:
        raw_comp *= 20
    elif 5 < raw_comp <= 10:
        raw_comp *= 10
    if raw_comp == 0 and not director_guidance.strip():
        raw_comp = 85

    raw_muts = synth.get("prompt_mutations") or {}
    clean_pos = [
        t.strip() for t in (raw_muts.get("positive_additions") or [])
        if isinstance(t, str) and 2 <= len(t.strip()) <= 55
        and ".safetensors" not in t.lower() and "set_" not in t.lower()
    ][:4]
    clean_neg = [
        t.strip() for t in (raw_muts.get("negative_additions") or [])
        if _is_valid_negative_tag(t)
    ][:6]

    # Pick winning_set_recommendation using empirical leaderboard when available, unless LLM chose a tied best
    best_empirical_sid = sorted(
        set_ids,
        key=lambda sid: (
            per_set.get(sid, {}).get("fitness", 0.0),
            per_set.get(sid, {}).get("tiers", {}).get("S", 0) + per_set.get(sid, {}).get("tiers", {}).get("A", 0),
        ),
        reverse=True,
    )[0]
    rec_sid = synth.get("winning_set_recommendation")
    if rec_sid not in set_ids or (per_set.get(best_empirical_sid, {}).get("fitness", 0.0) > per_set.get(rec_sid, {}).get("fitness", 0.0)):
        rec_sid = best_empirical_sid

    dossier = {
        "thinking_scratchpad": synth.get("thinking_scratchpad", ""),
        "biometric_scores": biometric_scores,
        "director_compliance_score": raw_comp,
        "contrastive_critique": synth.get("contrastive_critique") or {
            "chosen_strengths": "Synthesis model produced no valid critique; see per-image observations.",
            "rejected_defects": "n/a", "differential_summary": "n/a"},
        "visual_observations": observations,
        "prompt_mutations": {"positive_additions": clean_pos, "negative_additions": clean_neg},
        "slider_adjustments": sliders,
        "lora_swaps": swaps,
        "winning_set_recommendation": rec_sid,
        "causal_reasoning": synth.get("causal_reasoning") or "Synthesis model returned no valid reasoning.",
        "grounding": grounding,
        "per_image_analysis": analyses,
        "vision_model": vision_model,
        "text_model": text_model,
        "model_used": f"{vision_model} (vision) + {text_model} (synthesis)",
    }
    synth_log(f"SYNTHESIS DONE sliders={len(sliders)} swaps={len(swaps)} grounded={grounding['grounded']} winner={rec_sid}")
    return dossier
