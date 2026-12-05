"""
Shared Recipe, LoRA Catalog, and Vision Model Utilities (Pure Library)
=====================================================================
Decoupled helper module for `dataset_450_webui.py` (Port 8886) with zero
import-time filesystem side effects.
"""

import copy
import json
import os
import re
import struct
import sys
import time
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from zit_paths import get_comfy_loras_dir, get_ollama_url, get_workspace_dir  # noqa: E402

WORKSPACE_DIR = get_workspace_dir()
GOLDEN_ANCHOR_DIR = WORKSPACE_DIR / "Golden_Vault_Archive"
EVOLVED_CHAR_PATH = BASE_DIR / "data" / "characters" / "vespera_evolved.json"
BASE_CHAR_PATH = BASE_DIR / "data" / "characters" / "vespera.json"
COMFY_LORAS_DIR = get_comfy_loras_dir()
OLLAMA_URL = get_ollama_url()

PREFERRED_VISION_MODEL = os.environ.get("VESPERA_VISION_MODEL", "qwen2.5-vl-7b-instruct-q4_k_m")
FALLBACK_VISION_MODEL = "qwen2.5vl:3b"

MAX_HELPER_LORAS = 4  # 1 baseline character LoRA (master_identity) + max 4 helper LoRAs = 5 max total

_VISION_CACHE: Dict[str, object] = {"time": 0.0, "model": FALLBACK_VISION_MODEL}
_ZIT_COMPAT_CACHE: Dict[str, tuple] = {}

GUIDANCE_CATEGORY_TRIGGERS = {
    "experimental": "Experimental",
    "detailer": "Detailer",
    "lighting": "Lighting",
    "realism": "Realism",
    "skin": "Skin",
    "photo": "Photo",
    "xxx": "XXX",
}
GUIDANCE_FRESH_WORDS = re.compile(
    r"\b(fresh|completely new|brand new|never used|new loras?|different loras?|new stack)\b"
)
GUIDANCE_STOPWORDS = {
    "more", "less", "different", "better", "the", "a", "an", "experimental", "detailer", "lighting",
    "realism", "skin", "completely", "fresh", "new", "out", "all", "any", "something", "anything", "some", "to",
}


def get_available_vision_model() -> str:
    """Checks Ollama for the vision model (cached 5s) to eliminate blocking HTTP timeouts."""
    now = time.time()
    if now - float(_VISION_CACHE["time"]) < 5.0:
        return str(_VISION_CACHE["model"])

    vision_model = FALLBACK_VISION_MODEL
    try:
        req = urllib.request.Request(f"{OLLAMA_URL}/api/tags")
        with urllib.request.urlopen(req, timeout=0.5) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                installed = [m.get("name", "") for m in data.get("models", [])]
                for m in installed:
                    if PREFERRED_VISION_MODEL in m or "qwen2.5-vl-7b" in m or "qwen2.5vl:7b" in m:
                        vision_model = m
                        break
                else:
                    for m in installed:
                        if FALLBACK_VISION_MODEL in m or "qwen2.5vl" in m:
                            vision_model = m
                            break
    except Exception:
        pass

    _VISION_CACHE["model"] = vision_model
    _VISION_CACHE["time"] = now
    return vision_model


def _is_zit_compatible_lora(lora_path: Path) -> bool:
    """Checks safetensors header keys to ensure a LoRA targets ZIT/Lumina2 rather than FLUX or SDXL."""
    try:
        mtime = lora_path.stat().st_mtime
        key = str(lora_path)
        cached = _ZIT_COMPAT_CACHE.get(key)
        if cached and cached[0] == mtime:
            return cached[1]
        with open(lora_path, "rb") as f:
            header_len = struct.unpack("<Q", f.read(8))[0]
            header = json.loads(f.read(header_len).decode("utf-8"))
        is_zit = any(
            ("diffusion_model" in k or "layers_" in k or "noise_refiner" in k)
            for k in header.keys() if k != "__metadata__"
        )
        _ZIT_COMPAT_CACHE[key] = (mtime, is_zit)
        return is_zit
    except Exception:
        return True


def get_tagged_lora_catalog() -> dict:
    """Scans the ComfyUI models/loras folder and groups ZIT-compatible LoRAs by category prefix."""
    catalog: Dict[str, List[str]] = {}
    if not COMFY_LORAS_DIR.exists():
        return catalog
    for f in COMFY_LORAS_DIR.glob("*.safetensors"):
        if not _is_zit_compatible_lora(f):
            continue
        name = f.name
        match = re.match(r"^([A-Za-z0-9]+)[_-]", name)
        category = match.group(1) if match else "Other"
        catalog.setdefault(category, []).append(name)
    return catalog


def find_lora_in_catalog(query: str, catalog: Optional[dict] = None) -> Optional[str]:
    """Fuzzy matches a search term against all safetensors in the ComfyUI LoRAs folder."""
    if catalog is None:
        catalog = get_tagged_lora_catalog()
    q_clean = query.lower().strip().replace(" ", "_")
    q_norm = re.sub(r"[\s_\-]+", "_", query.lower().strip())
    all_files: List[str] = []
    for items in catalog.values():
        all_files.extend(items)

    for f in all_files:
        f_low = f.lower()
        f_norm = re.sub(r"[\s_\-]+", "_", f_low)
        if q_clean == f_low or q_clean == Path(f_low).stem or q_norm == f_norm or q_norm == Path(f_norm).stem:
            return f
        if len(q_norm) >= 4 and q_norm in f_norm:
            return f

    tokens = [t for t in re.split(r"[\s_\-]+", q_norm) if len(t) >= 3]
    if tokens:
        best_match = None
        best_count = 0
        for f in all_files:
            f_low = f.lower()
            matched_tokens = sum(1 for t in tokens if t in f_low)
            if matched_tokens > best_count:
                best_count = matched_tokens
                best_match = f
        if best_count > 0:
            return best_match
    return None


def _positive_guidance_lines(notes: str) -> List[str]:
    """Guidance lines that are not pure dislikes."""
    out = []
    for line in notes.splitlines():
        ll = line.strip().lower()
        if not ll or re.match(r"^(dislike|hate|avoid|don'?t like)", ll):
            continue
        out.append(ll)
    return out


def parse_banned_loras(notes: str, catalog: Optional[dict] = None) -> List[str]:
    """Finds LoRAs the director wants banned/dropped."""
    if catalog is None:
        catalog = get_tagged_lora_catalog()
    banned: List[str] = []
    patterns = [
        r"(?:don'?t\s+use|do\s+not\s+use|stop\s+using|never\s+use|no\s+more|remove|drop|ban|exclude)\s+([a-zA-Z0-9_\-\.\s]+?)(?:anymore|again|\n|$|,|\.)",
        r"(?:dislike\s*:\s*lora\s+)([a-zA-Z0-9_\-\.\s]+)",
    ]
    for pat in patterns:
        for match in re.finditer(pat, notes.lower()):
            raw_target = match.group(1).strip()
            clean = re.sub(r"\b(the|a|an|lora|safetensors)\b", "", raw_target).strip()
            if len(clean) >= 3:
                found = find_lora_in_catalog(clean, catalog)
                if found and found not in banned:
                    banned.append(found)
    return banned


def parse_guidance_intent(notes: str) -> dict:
    """Returns {'categories': [ordered unique categories requested], 'fresh': bool, 'banned_loras': list}."""
    lines = _positive_guidance_lines(notes)
    joined = "\n".join(lines)
    cats: List[str] = []
    for trig_kw, cat_name in GUIDANCE_CATEGORY_TRIGGERS.items():
        pattern = (
            rf"(?:(?:try|use|test|want|explore|apply|add|can|switch\s+to)\s+(?:a\s+|an\s+|different\s+|some\s+|cinematic\s+)?{trig_kw}"
            rf"|{trig_kw}\s+(?:loras?|stack|helper))"
        )
        if re.search(pattern, joined) and cat_name not in cats:
            cats.append(cat_name)
    banned = parse_banned_loras(notes)
    return {"categories": cats, "fresh": bool(GUIDANCE_FRESH_WORDS.search(joined)), "banned_loras": banned}


def deduplicate_lora_stack(loras: list, max_loras: int = MAX_HELPER_LORAS) -> list:
    """Ensures each LoRA file appears at most once in a stack and enforces the helper LoRA hard cap."""
    seen: Dict[str, dict] = {}
    deduped: List[dict] = []
    for entry in loras:
        name = entry.get("lora")
        if not name:
            continue
        if name in seen:
            existing = seen[name]
            existing["strength_model"] = max(float(existing.get("strength_model", 0.0)), float(entry.get("strength_model", 0.0)))
            existing["strength_clip"] = max(float(existing.get("strength_clip", 0.0)), float(entry.get("strength_clip", 0.0)))
        else:
            seen[name] = entry
            deduped.append(entry)
    return deduped[:max_loras]


def match_lora_name(target: str, lora_filename: str) -> bool:
    """Robust token-aware matcher for LoRA names and target keywords."""
    clean_target = re.sub(r"[^a-z0-9]+", " ", target.lower()).strip()
    clean_filename = re.sub(r"[^a-z0-9]+", " ", lora_filename.lower().replace(".safetensors", "")).strip()
    raw_fname = lora_filename.lower().replace(".safetensors", "")
    if clean_target.replace(" ", "_") == raw_fname or clean_target == raw_fname:
        return True
    target_words = [w for w in clean_target.split() if w not in {"slider", "lora", "the", "to", "at", "down", "up"}]
    file_words = clean_filename.split()
    if target_words and all(any(tw == fw or (len(tw) > 3 and tw in fw) for fw in file_words) for tw in target_words):
        return True
    return False


def parse_and_apply_director_guidance(
    notes: str,
    tier_def: dict,
    loras_list: list,
    set_key: str = "set_a",
    used_pool: Optional[set] = None,
    exclude_pool: Optional[set] = None,
    set_index: int = 0,
    pinned_loras: Optional[set] = None,
) -> list:
    """Natural Language semantic parser for Director Guidance overrides."""
    updated_loras = copy.deepcopy(loras_list)
    notes_lower = notes.lower()
    catalog = get_tagged_lora_catalog()
    used_pool = used_pool if used_pool is not None else set()
    exclude_pool = set(exclude_pool) if exclude_pool else set()
    pinned_loras = set(pinned_loras) if pinned_loras else set()

    banned = parse_banned_loras(notes, catalog)
    if banned:
        exclude_pool.update(banned)
        updated_loras = [e for e in updated_loras if e.get("lora") not in banned or e.get("lora") in pinned_loras]

    swap_matches = re.findall(
        r"(?:swap|replace)\s+([a-zA-Z0-9_\-\s]+?)\s+(?:for|with)\s+([a-zA-Z0-9_\-\s]+?)(?=$|,|\n|\bboost\b|\bincrease\b|\bease\b|\blower\b|\breduce\b|\bset\b)",
        notes_lower,
    )
    for old_kw, new_kw in swap_matches:
        matched_new = find_lora_in_catalog(new_kw.strip(), catalog)
        if matched_new:
            old_clean = old_kw.strip().lower().replace(" ", "_")
            old_raw = old_kw.strip().lower()
            for entry in updated_loras:
                if entry.get("lora") in pinned_loras:
                    continue
                elora = entry.get("lora", "").lower()
                if old_clean in elora or old_raw in elora or old_clean in elora.replace(" ", "_"):
                    entry["lora"] = matched_new
                    entry["role"] = f"swapped per director guidance: {new_kw.strip()}"
                    used_pool.add(matched_new)
                    break

    extracted_slider_commands = []
    val_pattern = r"([0-9]*\.?[0-9]+(?:\s*-\s*[0-9]*\.?[0-9]+)?)"
    for v_str, t_str in re.findall(
        r"(?:more like|around|about)\s+" + val_pattern + r"\s+for\s+(?:the\s+)?([a-zA-Z0-9_\-\s]+)",
        notes_lower,
    ):
        extracted_slider_commands.append((t_str.strip(), v_str.strip()))

    p_inverted = (
        r"([a-zA-Z0-9_\-\s]+?)\s+(?:needs to be|should be|must be|is)?\s*"
        r"(?:brought|lowered|increased|boosted|set|dialed|adjusted|cut|cranked)?\s*"
        r"(?:down|up)?\s*(?:to\s+about|to\s+around|to|at|around|about)\s+" + val_pattern
    )
    for t_str, v_str in re.findall(p_inverted, notes_lower):
        clean_t = re.sub(r".*?(?:slot\s*#?[0-9]+(?:\s*\([a-z]\))?[:\s\-]*)", "", t_str).strip()
        clean_t = re.sub(r"^(?:the\s+|and\s+|ok\s+|please\s+)", "", clean_t).strip()
        extracted_slider_commands.append((clean_t, v_str.strip()))

    p_imperative = (
        r"(?:boost|increase|ease off|lower|reduce|set|bring|drop|turn|dial|crank|cut|put|keep)\s+"
        r"(?:down\s+|up\s+)?(?:the\s+)?([a-zA-Z0-9_\-\s]+?)\s+(?:down\s+|up\s+)?(?:to\s+about|to\s+around|to|at|around|about)\s+"
        + val_pattern
    )
    for t_str, v_str in re.findall(p_imperative, notes_lower):
        clean_t = re.sub(r"^(?:the\s+|and\s+|ok\s+|please\s+)", "", t_str).strip()
        extracted_slider_commands.append((clean_t, v_str.strip()))

    for target_name, val_str in extracted_slider_commands:
        if not target_name or len(target_name) < 2:
            continue
        try:
            if "-" in val_str:
                parts = [float(x.strip()) for x in val_str.split("-") if x.strip()]
                val = sum(parts) / len(parts) if parts else 0.25
            else:
                val = float(val_str)
            matched_any = False
            for entry in updated_loras:
                if match_lora_name(target_name, entry.get("lora", "")):
                    entry["strength_model"] = round(val, 2)
                    entry["strength_clip"] = round(val * 0.5, 2)
                    matched_any = True
            if not matched_any:
                cat_match = find_lora_in_catalog(target_name.strip(), catalog)
                if cat_match and len(updated_loras) < MAX_HELPER_LORAS:
                    updated_loras.append({
                        "lora": cat_match,
                        "strength_model": round(val, 2),
                        "strength_clip": round(val * 0.5, 2),
                        "role": f"injected per director slider command: {target_name.strip()}",
                    })
                    used_pool.add(cat_match)
        except ValueError:
            pass

    intent = parse_guidance_intent(notes)
    categories = list(intent["categories"])
    if intent["fresh"] and not categories:
        categories = ["Experimental", "Detailer", "Realism", "Lighting", "Skin"]
    if categories:
        k = set_index % len(categories)
        categories = categories[k:] + categories[:k]
    max_new = 2 if not intent["categories"] else min(len(categories), 3)

    new_names: set = set()

    def _replaceable_index() -> Optional[int]:
        for i in range(len(updated_loras) - 1, -1, -1):
            nm = updated_loras[i].get("lora", "")
            if nm.startswith(("Body_", "Body-")) or nm in new_names or nm in pinned_loras:
                continue
            return i
        return None

    preferred_experimental = [
        "Experimental-Famegrid_Spice.safetensors",
        "Experimental-Sleeper_Style.safetensors",
        "Experimental-Subject_Vibes.safetensors",
        "Experimental-Scene_Smith.safetensors",
        "Experimental-Octane_3D.safetensors",
        "Experimental_famegrid_spice_v2_z_image_fp32.safetensors",
        "Experimental_sleeper_v2.safetensors",
        "Experimental_subjectplus_vibes_v1.safetensors",
        "Experimental_ZIT- RazsSceneSmith-Mk.1.safetensors",
        "Experimental_OctaneRenderZ.safetensors",
    ]
    injected = 0
    for cat_name in categories:
        if injected >= max_new:
            break
        cands = list(catalog.get(cat_name, []))
        if cat_name == "Experimental":
            cands = [c for c in preferred_experimental if c in cands] + [c for c in cands if c not in preferred_experimental]
        current = {e.get("lora") for e in updated_loras}
        cands = [c for c in cands if c not in current and c not in used_pool and c not in exclude_pool]
        if not cands:
            continue
        chosen = cands[0]
        entry = {
            "lora": chosen,
            "strength_model": 0.24,
            "strength_clip": 0.12,
            "enabled": True,
            "role": f"exploratory {cat_name.lower()} stack per director guidance",
        }
        if len(updated_loras) < MAX_HELPER_LORAS:
            updated_loras.append(entry)
        else:
            idx = _replaceable_index()
            if idx is None:
                continue
            updated_loras[idx] = entry
        used_pool.add(chosen)
        new_names.add(chosen)
        injected += 1

    for dm in re.findall(r"(?:try|use|add|include|apply)\s+([a-zA-Z0-9_\-]+)", "\n".join(_positive_guidance_lines(notes))):
        if dm in GUIDANCE_STOPWORDS or len(dm) < 4:
            continue
        found = find_lora_in_catalog(dm, catalog)
        if found and found not in exclude_pool and found not in {e.get("lora") for e in updated_loras}:
            entry = {
                "lora": found,
                "strength_model": 0.25,
                "strength_clip": 0.12,
                "enabled": True,
                "role": f"injected per director request: {dm}",
            }
            if len(updated_loras) < MAX_HELPER_LORAS:
                updated_loras.append(entry)
            else:
                idx = _replaceable_index()
                if idx is not None:
                    updated_loras[idx] = entry
            used_pool.add(found)
            new_names.add(found)

    return deduplicate_lora_stack(updated_loras)
