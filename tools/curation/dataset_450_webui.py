"""
Vespera ZIT 450-Dataset Balance, Sweep Review & JoyCaption Studio (Port 8886)
=============================================================================
Standalone FastAPI backend for reviewing sweep renders destined for the
450-image Character LoRA training dataset.

Key capabilities:
- Full parity with Curation Studio sorting, filtering, ratings (S/A/B/C/F),
  side-by-side full/face-crop inspection, notes, and slot swimlanes.
- 65-Slot / 5-Tier Character LoRA Ratio Blueprint totaling 450 images
  (T1: 120, T2: 70, T3: 105, T4: 65, T5: 90), customizable via config.
- Soft Quota Guard & Round/Seed diversity detection per slot.
- Structured mutation/failure flagging (auto-unlocks & queues for purge).
- Direct ComfyUI Deficit Dispatcher: computes exact missing slot counts
  and queues ONLY needed slots with Locked Active Set recipes.
- Configurable (non-hardcoded) workspace & staging paths, true file-copy staging
  (shutil.copy2, zero hardlinks), and background JoyCaption Alpha Two runner.
"""

import copy
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Body, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse
from PIL import Image
import uvicorn

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from zit_paths import (  # noqa: E402
    get_comfy_custom_nodes_dir,
    get_comfy_output_dir,
    get_comfy_url,
    get_workspace_dir,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recipe_core  # noqa: E402
import vision_synthesis  # noqa: E402

app = FastAPI(title="ZIT Dataset Balance & Curation Studio")

DATA_DIR = BASE_DIR / "data"
CONFIG_PATH = DATA_DIR / "dataset_450_config.json"
DB_PATH = DATA_DIR / "dataset_450_manifest.db"
RECIPE_PATH = DATA_DIR / "tier_lora_recipes_phase1.json"
DATASET_RECIPE_PATH = DATA_DIR / "dataset_450_recipes.json"
COMFY_NODE_RECIPE_PATH = get_comfy_custom_nodes_dir() / "data" / "tier_lora_recipes_phase1.json"
DATASET_DOSSIER_PATH = DATA_DIR / "dataset_450_synthesis_dossier.json"
API_PROMPT_TEMPLATE_PATH = DATA_DIR / "phase1_api_prompt_template.json"
API_PROMPT_TEMPLATE_FACEDETAILER_PATH = DATA_DIR / "phase1_api_prompt_template_facedetailer.json"
MATRIX_VAULT_PATH = DATA_DIR / "zit_matrix_poses_2275.json"
SLOTS_50_PATH = DATA_DIR / "zit_50_pose_slots.json"
TURNAROUND_REF_PATH = DATA_DIR / "vespera_turnaround_reference.png"
JOYCAPTION_SCRIPT = BASE_DIR / "scripts" / "run_joycaption_folder.py"
HTML_PATH = Path(__file__).resolve().parent / "dataset_450_studio.html"

COMFY_OUTPUT_ROOT = get_comfy_output_dir()
DEFAULT_WORKSPACE_DIR = str(get_workspace_dir())
COMFY_URL = get_comfy_url()
_LOCAL_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

TIER_SLOT_BLUEPRINTS: Dict[str, Dict[str, Any]] = {
    "T1": {"slots": list(range(0, 15)), "name": "Tier 1: Identity Anchors", "total_slots": 15},
    "T2": {"slots": list(range(15, 25)), "name": "Tier 2: Raw Anatomy & Boudoir", "total_slots": 10},
    "T3": {"slots": list(range(25, 40)), "name": "Tier 3: Wardrobe Agnosticism", "total_slots": 15},
    "T4": {"slots": list(range(40, 50)), "name": "Tier 4: 3D Spatial Awareness", "total_slots": 10},
    "T5": {"slots": list(range(50, 65)), "name": "Tier 5: Candid Lifestyle", "total_slots": 15},
}

TIER_OFFSET = {"T1": 0, "T2": 15, "T3": 25, "T4": 40, "T5": 50}

POSITIVE_TAGS = [
    "Perfect Face",
    "Natural Skin / Pores",
    "Great Anatomy",
    "Sharp Details",
    "Good Lighting",
    "On-Prompt Pose",
]

DEFECT_TAGS = [
    "Mutations",
    "Face Drift",
    "Plastic Skin",
    "Bad Framing",
    "Bad Lighting",
]

_RENDERS_CACHE: Dict[str, Any] = {"time": 0.0, "tier": None, "workspace": None, "payload": None}
_SLOT_NAME_CACHE: Optional[Dict[int, str]] = None
_HUD_CACHE: Dict[str, Any] = {"vram_time": 0.0, "vram_info": {"used_mb": 0, "total_mb": 12288, "pct": 0}}

_CAPTION_LOCK = threading.Lock()
_CAPTION_JOB: Dict[str, Any] = {
    "running": False,
    "status": "idle",
    "staging_dir": "",
    "total_pngs": 0,
    "captioned_txts": 0,
    "started_at": 0.0,
    "finished_at": 0.0,
    "returncode": None,
    "logs": [],
    "process": None,
}
_SYNTH_STATE: Dict[str, Any] = {"running": False, "stage": "Idle", "updated_at": 0.0}


def _sanitize_lora_stack(loras: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Normalize a list of LoRA slot dicts for unified global persistence."""
    cleaned: List[Dict[str, Any]] = []
    seen: set = set()
    for entry in loras or []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("lora") or "").strip()
        if not name or name == "None" or name.lower() in seen:
            continue
        seen.add(name.lower())
        try:
            sm = round(max(0.0, min(2.0, float(entry.get("strength_model", 0.3)))), 2)
        except (TypeError, ValueError):
            sm = 0.3
        try:
            sc_raw = entry.get("strength_clip")
            sc = round(max(0.0, min(2.0, float(sc_raw if sc_raw is not None else sm * 0.5))), 2)
        except (TypeError, ValueError):
            sc = round(sm * 0.5, 2)
        cleaned.append({
            "lora": name,
            "strength_model": sm,
            "strength_clip": sc,
            "enabled": bool(entry.get("enabled", True)),
            "role": str(entry.get("role") or "unified global stack").strip(),
        })
    return cleaned


def _sync_global_stack_across_tiers(recipe_data: Dict[str, Any], global_loras: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Mirror one locked LoRA stack identically across T1-T5 and set_a/b/c."""
    clean_stack = _sanitize_lora_stack(global_loras)
    recipe_data["global_stack"] = copy.deepcopy(clean_stack)
    tiers = recipe_data.setdefault("tiers", {})
    for t in ("T1", "T2", "T3", "T4", "T5"):
        tdef = tiers.setdefault(t, {"name": f"Tier {t}", "description": ""})
        tdef["active_set"] = "set_a"
        tdef["loras"] = copy.deepcopy(clean_stack)
        sets = tdef.setdefault("sets", {})
        for sk in ("set_a", "set_b", "set_c"):
            sets[sk] = {
                "name": "Unified Global Master Stack",
                "loras": copy.deepcopy(clean_stack),
            }
    return recipe_data


def load_dataset_recipes() -> Dict[str, Any]:
    """Load dedicated 450-dataset recipes, ensuring global_stack is populated."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATASET_RECIPE_PATH.exists() and RECIPE_PATH.exists():
        shutil.copy2(RECIPE_PATH, DATASET_RECIPE_PATH)
    data: Dict[str, Any] = {"tiers": {}}
    if DATASET_RECIPE_PATH.exists():
        try:
            data = json.loads(DATASET_RECIPE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    if "global_stack" not in data or not isinstance(data.get("global_stack"), list):
        t1 = (data.get("tiers") or {}).get("T1", {})
        fallback = t1.get("loras") or ((t1.get("sets") or {}).get("set_a") or {}).get("loras") or []
        if fallback:
            _sync_global_stack_across_tiers(data, fallback)
    return data


def save_dataset_recipes(recipe_data: Dict[str, Any]) -> None:
    """Atomically persist dedicated 450-dataset recipes and sync Phase 1 JSON copies."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp = DATASET_RECIPE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(recipe_data, indent=2), encoding="utf-8")
    tmp.replace(DATASET_RECIPE_PATH)
    shutil.copy2(DATASET_RECIPE_PATH, RECIPE_PATH)
    if COMFY_NODE_RECIPE_PATH.parent.exists():
        shutil.copy2(DATASET_RECIPE_PATH, COMFY_NODE_RECIPE_PATH)


def default_slot_quotas() -> Dict[str, int]:
    """Weighted Character LoRA 450-image ratio across all 65 pose slots.

    T1 (0..14): 15 x 8 = 120
    T2 (15..24): 10 x 7 = 70
    T3 (25..39): 15 x 7 = 105
    T4 (40..44): 5 x 7 = 35, (45..49): 5 x 6 = 30 -> 65
    T5 (50..64): 15 x 6 = 90
    Total = 450
    """
    quotas: Dict[str, int] = {}
    for s in range(0, 15):
        quotas[str(s)] = 8
    for s in range(15, 25):
        quotas[str(s)] = 7
    for s in range(25, 40):
        quotas[str(s)] = 7
    for s in range(40, 45):
        quotas[str(s)] = 7
    for s in range(45, 50):
        quotas[str(s)] = 6
    for s in range(50, 65):
        quotas[str(s)] = 6
    return quotas


def load_config() -> Dict[str, Any]:
    """Load persisted config without overwriting user-specified paths."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cfg = {
        "workspace_dir": DEFAULT_WORKSPACE_DIR,
        "staging_dir": "",
        "trigger_prefix": "vespera, ",
        "slot_quotas": default_slot_quotas(),
    }
    if CONFIG_PATH.exists():
        try:
            saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                if "workspace_dir" in saved and saved["workspace_dir"]:
                    cfg["workspace_dir"] = str(saved["workspace_dir"])
                if "staging_dir" in saved:
                    cfg["staging_dir"] = str(saved["staging_dir"] or "")
                if "trigger_prefix" in saved and saved["trigger_prefix"] is not None:
                    cfg["trigger_prefix"] = str(saved["trigger_prefix"])
                if isinstance(saved.get("slot_quotas"), dict):
                    merged = default_slot_quotas()
                    for k, v in saved["slot_quotas"].items():
                        if str(k) in merged:
                            try:
                                merged[str(k)] = max(0, int(v))
                            except (TypeError, ValueError):
                                pass
                    cfg["slot_quotas"] = merged
        except Exception:
            pass
    else:
        save_config(cfg)
    return cfg


def save_config(cfg: Dict[str, Any]) -> None:
    """Atomically persist config JSON with UTF-8 encoding."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    tmp.replace(CONFIG_PATH)


def get_db() -> sqlite3.Connection:
    """Return SQLite connection configured with WAL mode and 5000ms busy timeout."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=5.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    return conn


def init_db() -> None:
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS dataset_renders (
            render_key TEXT PRIMARY KEY,
            workspace_dir TEXT NOT NULL,
            filename TEXT NOT NULL,
            slot_id INTEGER DEFAULT 0,
            slot_in_tier INTEGER DEFAULT 1,
            round_number INTEGER DEFAULT 1,
            tier TEXT DEFAULT 'T1',
            seed INTEGER DEFAULT 0,
            set_id TEXT DEFAULT 'default',
            set_name TEXT DEFAULT 'Primary Recipe',
            rpg_tier TEXT DEFAULT '',
            is_locked INTEGER DEFAULT 0,
            is_skipped INTEGER DEFAULT 0,
            defect_flags TEXT DEFAULT '[]',
            positive_flags TEXT DEFAULT '[]',
            director_note TEXT DEFAULT '',
            composite_parity_score REAL DEFAULT 0.0,
            dermal_pore_score REAL DEFAULT 0.0,
            rg_color_ratio REAL DEFAULT 1.0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            synth_evaluated INTEGER DEFAULT 0,
            UNIQUE(workspace_dir, filename)
        )
        """
    )
    cur.execute("PRAGMA table_info(dataset_renders)")
    cols = {r[1] for r in cur.fetchall()}
    if "positive_flags" not in cols:
        cur.execute("ALTER TABLE dataset_renders ADD COLUMN positive_flags TEXT DEFAULT '[]'")
    if "synth_evaluated" not in cols:
        cur.execute("ALTER TABLE dataset_renders ADD COLUMN synth_evaluated INTEGER DEFAULT 0")
    conn.commit()
    conn.close()


init_db()


def norm_tier(raw: Any) -> str:
    s = str(raw or "T1").upper().strip()
    for t in ("T1", "T2", "T3", "T4", "T5"):
        if t in s:
            return t
    if "1" in s:
        return "T1"
    if "2" in s:
        return "T2"
    if "3" in s:
        return "T3"
    if "4" in s:
        return "T4"
    if "5" in s:
        return "T5"
    return "T1"


def tier_for_slot(slot_id: int) -> str:
    for t_key, bp in TIER_SLOT_BLUEPRINTS.items():
        if slot_id in bp["slots"]:
            return t_key
    return "T1"


def get_slot_names() -> Dict[int, str]:
    """Load human-readable archetype names for slots 0..64 from pose vaults."""
    global _SLOT_NAME_CACHE
    if _SLOT_NAME_CACHE is not None:
        return _SLOT_NAME_CACHE

    names: Dict[int, str] = {i: f"Slot #{i:02d}" for i in range(65)}
    if MATRIX_VAULT_PATH.exists():
        try:
            vault = json.loads(MATRIX_VAULT_PATH.read_text(encoding="utf-8"))
            for t_key in ("tier1", "tier2", "tier3", "tier4", "tier5"):
                for item in vault.get(t_key, []):
                    gid = item.get("global_slot_id")
                    if gid is not None and int(gid) in names and names[int(gid)].startswith("Slot #"):
                        raw_name = str(item.get("name", ""))
                        m = re.search(r"\(([^)]+)\)", raw_name)
                        label = m.group(1).strip() if m else raw_name
                        if label:
                            names[int(gid)] = label
        except Exception:
            pass

    if SLOTS_50_PATH.exists():
        try:
            s50 = json.loads(SLOTS_50_PATH.read_text(encoding="utf-8"))
            idx = 0
            for t_key in ("tier1", "tier2", "tier3", "tier4"):
                for item in s50.get(t_key, []):
                    if idx < 50 and names[idx].startswith("Slot #"):
                        raw_name = str(item.get("name", ""))
                        m = re.search(r"\(([^)]+)\)", raw_name)
                        names[idx] = m.group(1).strip() if m else raw_name
                    idx += 1
        except Exception:
            pass

    _SLOT_NAME_CACHE = names
    return names


def calculate_composite_parity(pore_val: float, rg_val: float) -> float:
    """Deterministic fallback parity score when dossier scores aren't attached."""
    p_norm = max(0.0, min(1.0, (float(pore_val or 0.0) - 200.0) / 450.0))
    rg_dev = abs(float(rg_val or 1.35) - 1.35)
    rg_norm = max(0.0, 1.0 - rg_dev / 0.45)
    return round(max(0.0, min(1.0, 0.65 * p_norm + 0.35 * rg_norm)), 3)


def make_render_key(workspace_dir: str, filename: str) -> str:
    return f"{os.path.normcase(os.path.normpath(workspace_dir))}::{filename}"


def invalidate_cache() -> None:
    _RENDERS_CACHE["time"] = 0.0


def parse_render_entry(workspace_path: Path, png_path: Path, meta_data: Optional[dict]) -> Dict[str, Any]:
    """Normalize metadata from .meta.json or fallback filename/txt inspection."""
    fname = png_path.name
    data = meta_data or {}

    m_sr = re.search(r"(T\d+)_S(\d+)_R(\d+)", fname, re.IGNORECASE)
    if m_sr:
        parsed_tier = norm_tier(m_sr.group(1))
        parsed_sit = int(m_sr.group(2))
        parsed_round = int(m_sr.group(3))
    else:
        parsed_tier = norm_tier(data.get("tier", "T1"))
        parsed_sit = int(data.get("slot_in_tier") or 1)
        parsed_round = int(data.get("round_number") or 1)

    t_key = norm_tier(data.get("tier", parsed_tier))
    if "slot_id" in data and data["slot_id"] is not None:
        slot_id = int(data["slot_id"])
    else:
        slot_id = TIER_OFFSET.get(t_key, 0) + max(0, parsed_sit - 1)
    slot_id = max(0, min(64, slot_id))
    t_key = tier_for_slot(slot_id)
    slot_in_tier = int(data.get("slot_in_tier") or (slot_id - TIER_OFFSET.get(t_key, 0) + 1))
    round_num = int(data.get("round_number") or parsed_round)

    caption = data.get("training_caption", "")
    if not caption:
        txt_path = png_path.with_suffix(".txt")
        if txt_path.exists():
            try:
                caption = txt_path.read_text(encoding="utf-8", errors="replace").strip()
            except Exception:
                caption = ""

    pore_score = float(data.get("dermal_pore_score", 0.0) or 0.0)
    rg_ratio = float(data.get("rg_color_ratio", 1.35) or 1.35)
    parity = float(data.get("parity_score") or calculate_composite_parity(pore_score, rg_ratio))

    return {
        "filename": fname,
        "crop_filename": data.get("crop_filename", f"crop_{fname}"),
        "slot_id": slot_id,
        "slot_in_tier": slot_in_tier,
        "round_number": round_num,
        "tier": t_key,
        "set_id": data.get("set_id", "default"),
        "set_name": data.get("set_name", "Golden Master"),
        "seed": int(data.get("seed", 0) or 0),
        "framing": data.get("framing", "medium"),
        "pose": data.get("pose", ""),
        "expression": data.get("expression", ""),
        "dermal_pore_score": pore_score,
        "rg_color_ratio": rg_ratio,
        "parity_score": parity,
        "culling_status": data.get("culling_status", "PASS"),
        "training_caption": caption,
        "wardrobe": data.get("wardrobe", ""),
        "scene": data.get("scene", ""),
        "pose_name": data.get("pose_name", "") or get_slot_names().get(slot_id, f"Slot #{slot_id}"),
        "active_lora_stack": data.get("active_lora_stack", []),
        "meta_rpg_tier": str(data.get("rpg_tier", "") or "").upper(),
        "meta_director_note": str(data.get("director_note", "") or ""),
        "mtime": png_path.stat().st_mtime if png_path.exists() else 0.0,
    }


def scan_workspace_renders(workspace_dir: Path) -> List[Dict[str, Any]]:
    """Scan workspace_dir for render PNGs and sidecar .meta.json files."""
    if not workspace_dir.exists() or not workspace_dir.is_dir():
        return []

    meta_by_filename: Dict[str, dict] = {}
    for mf in workspace_dir.glob("*.meta.json"):
        try:
            d = json.loads(mf.read_text(encoding="utf-8"))
            fn = d.get("filename")
            if fn:
                meta_by_filename[fn] = d
        except Exception:
            pass

    entries: List[Dict[str, Any]] = []
    seen_pngs = set()

    # Prefer PNGs that exist on disk
    for png_p in sorted(workspace_dir.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True):
        if png_p.name.startswith("crop_"):
            continue
        # Skip raw ComfyUI temp duplicates like T4_S01_R512_00001_.png if T4_S01_R512.png exists
        if re.search(r"_\d{5}_\.png$", png_p.name):
            canonical_name = re.sub(r"_\d{5}_\.png$", ".png", png_p.name)
            if (workspace_dir / canonical_name).exists():
                continue
        seen_pngs.add(png_p.name)
        entries.append(parse_render_entry(workspace_dir, png_p, meta_by_filename.get(png_p.name)))

    return entries


def compute_balance_summary(renders: List[Dict[str, Any]], cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Compute per-slot and per-tier balance against the 450-image blueprint."""
    slot_quotas: Dict[str, int] = cfg.get("slot_quotas", default_slot_quotas())
    slot_names = get_slot_names()

    by_slot: Dict[int, List[Dict[str, Any]]] = {i: [] for i in range(65)}
    for r in renders:
        sid = int(r["slot_id"])
        if 0 <= sid < 65:
            by_slot[sid].append(r)

    slot_coverage: Dict[str, Dict[str, Any]] = {}
    tier_balance: Dict[str, Dict[str, Any]] = {}

    total_target = 0
    total_accepted = 0
    total_deficit = 0
    total_overfill = 0
    total_mutated = 0
    total_unrated = 0

    for t_key, bp in TIER_SLOT_BLUEPRINTS.items():
        t_target = 0
        t_accepted = 0
        t_available = 0
        t_deficit = 0
        t_overfill = 0
        t_flagged = 0

        for sid in bp["slots"]:
            target = int(slot_quotas.get(str(sid), 0))
            items = by_slot.get(sid, [])
            accepted_items = [x for x in items if x["is_locked"] and not x["is_skipped"]]
            flagged_items = [
                x for x in items
                if (x["rpg_tier"] == "F" or len(x.get("defect_flags") or []) > 0)
            ]
            available_items = [
                x for x in items
                if not x["is_skipped"] and x["rpg_tier"] != "F" and len(x.get("defect_flags") or []) == 0
            ]

            acc_cnt = len(accepted_items)
            deficit = max(0, target - acc_cnt)
            overfill = max(0, acc_cnt - target)

            # Round diversity check among accepted renders
            rounds = [x["round_number"] for x in accepted_items]
            dup_rounds = len(rounds) != len(set(rounds))
            seeds = [x["seed"] for x in accepted_items if x["seed"] > 0]
            dup_seeds = len(seeds) != len(set(seeds))

            if acc_cnt == 0:
                status = "empty"
            elif acc_cnt < target:
                status = "underfilled"
            elif acc_cnt == target:
                status = "full"
            else:
                status = "overfilled"

            slot_coverage[str(sid)] = {
                "slot_id": sid,
                "tier": t_key,
                "slot_in_tier": sid - TIER_OFFSET[t_key] + 1,
                "name": slot_names.get(sid, f"Slot #{sid}"),
                "target": target,
                "accepted": acc_cnt,
                "available": len(available_items),
                "total_renders": len(items),
                "flagged_failed": len(flagged_items),
                "deficit": deficit,
                "overfill": overfill,
                "status": status,
                "duplicate_rounds": dup_rounds,
                "duplicate_seeds": dup_seeds,
            }

            t_target += target
            t_accepted += acc_cnt
            t_available += len(available_items)
            t_deficit += deficit
            t_overfill += overfill
            t_flagged += len(flagged_items)

        tier_balance[t_key] = {
            "tier": t_key,
            "name": bp["name"],
            "target": t_target,
            "accepted": t_accepted,
            "available": t_available,
            "flagged_failed": t_flagged,
            "deficit": t_deficit,
            "overfill": t_overfill,
            "pct_filled": round((t_accepted / t_target * 100.0) if t_target > 0 else 100.0, 1),
        }

        total_target += t_target
        total_accepted += t_accepted
        total_deficit += t_deficit
        total_overfill += t_overfill

    for r in renders:
        if r["rpg_tier"] == "F" or len(r.get("defect_flags") or []) > 0:
            total_mutated += 1
        if not r["is_skipped"] and not r["rpg_tier"]:
            total_unrated += 1

    # Add ratio shares relative to target_total
    for t_key, tb in tier_balance.items():
        tb["target_ratio_pct"] = round((tb["target"] / total_target * 100.0) if total_target > 0 else 0.0, 1)
        tb["actual_ratio_pct"] = round((tb["accepted"] / total_accepted * 100.0) if total_accepted > 0 else 0.0, 1)

    is_balanced = (total_accepted == total_target and total_deficit == 0 and total_overfill == 0)

    return {
        "slot_coverage": slot_coverage,
        "tier_balance": tier_balance,
        "overall": {
            "accepted_total": total_accepted,
            "target_total": total_target,
            "deficit_total": total_deficit,
            "overfill_total": total_overfill,
            "mutated_count": total_mutated,
            "unrated_count": total_unrated,
            "is_balanced": is_balanced,
            "pct_complete": round((total_accepted / total_target * 100.0) if total_target > 0 else 0.0, 1),
        },
    }


def list_workspace_presets() -> List[str]:
    """Discover existing ComfyUI output folders for quick workspace switching."""
    presets: List[str] = []
    if COMFY_OUTPUT_ROOT.exists():
        for child in sorted(COMFY_OUTPUT_ROOT.iterdir()):
            if child.is_dir():
                presets.append(str(child))
    if DEFAULT_WORKSPACE_DIR not in presets:
        presets.insert(0, DEFAULT_WORKSPACE_DIR)
    return presets


@app.get("/api/config")
def get_config():
    cfg = load_config()
    return {
        "config": cfg,
        "workspace_presets": list_workspace_presets(),
        "positive_tags": POSITIVE_TAGS,
        "defect_tags": DEFECT_TAGS,
        "slot_names": get_slot_names(),
    }


@app.post("/api/config")
def update_config(body: dict = Body(...)):
    invalidate_cache()
    cfg = load_config()

    if "workspace_dir" in body:
        ws = str(body.get("workspace_dir") or "").strip()
        if not ws:
            raise HTTPException(status_code=400, detail="workspace_dir cannot be empty")
        if body.get("create_if_missing", False):
            Path(ws).mkdir(parents=True, exist_ok=True)
        cfg["workspace_dir"] = ws

    if "staging_dir" in body:
        cfg["staging_dir"] = str(body.get("staging_dir") or "").strip()

    if "trigger_prefix" in body:
        cfg["trigger_prefix"] = str(body.get("trigger_prefix") or "vespera, ")

    if isinstance(body.get("slot_quotas"), dict):
        merged = dict(cfg["slot_quotas"])
        for k, v in body["slot_quotas"].items():
            if str(k) in merged:
                try:
                    merged[str(k)] = max(0, int(v))
                except (TypeError, ValueError):
                    pass
        cfg["slot_quotas"] = merged

    if body.get("reset_quotas_450"):
        cfg["slot_quotas"] = default_slot_quotas()

    save_config(cfg)
    return {"status": "saved", "config": cfg, "workspace_exists": Path(cfg["workspace_dir"]).exists()}


@app.get("/api/renders")
def get_renders(tier: Optional[str] = Query(None), workspace_dir: Optional[str] = Query(None)):
    """Dynamic render feed joined with SQLite state and 450-slot balance telemetry."""
    cfg = load_config()
    active_ws = (workspace_dir or cfg["workspace_dir"]).strip()
    ws_path = Path(active_ws)
    t_filter = (tier or "ALL").upper().strip()

    now = time.time()
    if (
        _RENDERS_CACHE.get("payload")
        and _RENDERS_CACHE.get("tier") == t_filter
        and _RENDERS_CACHE.get("workspace") == active_ws
        and (now - _RENDERS_CACHE.get("time", 0.0) < 1.5)
    ):
        return _RENDERS_CACHE["payload"]

    raw_renders = scan_workspace_renders(ws_path)

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT filename, is_locked, is_skipped, rpg_tier, defect_flags, positive_flags, director_note,
               composite_parity_score, dermal_pore_score, rg_color_ratio, synth_evaluated
        FROM dataset_renders
        WHERE workspace_dir = ?
        """,
        (os.path.normcase(os.path.normpath(active_ws)),),
    )
    db_map: Dict[str, Dict[str, Any]] = {}
    for row in cur.fetchall():
        try:
            flags = json.loads(row[4] or "[]")
        except Exception:
            flags = []
        try:
            pos_flags = json.loads(row[5] or "[]")
        except Exception:
            pos_flags = []
        db_map[row[0]] = {
            "is_locked": bool(row[1]),
            "is_skipped": bool(row[2]),
            "rpg_tier": row[3] or "",
            "defect_flags": flags if isinstance(flags, list) else [],
            "positive_flags": pos_flags if isinstance(pos_flags, list) else [],
            "director_note": row[6] or "",
            "parity_score": float(row[7] or 0.0),
            "synth_evaluated": bool(row[10]),
        }
    conn.close()

    tier_counts = {"T1": 0, "T2": 0, "T3": 0, "T4": 0, "T5": 0}
    enriched_all: List[Dict[str, Any]] = []

    # Track duplicate rounds/seeds per slot across non-skipped renders
    slot_round_counts: Dict[tuple, int] = {}
    slot_seed_counts: Dict[tuple, int] = {}

    for r in raw_renders:
        fname = r["filename"]
        st = db_map.get(fname, {})
        rpg_tier = st.get("rpg_tier") or r.get("meta_rpg_tier") or ""
        defect_flags = st.get("defect_flags", [])
        positive_flags = st.get("positive_flags", [])
        is_locked = st.get("is_locked", False)
        is_skipped = st.get("is_skipped", False)
        note = st.get("director_note") or r.get("meta_director_note") or ""
        parity = st.get("parity_score") or r["parity_score"]

        merged = {
            **r,
            "is_locked": is_locked,
            "is_skipped": is_skipped,
            "rpg_tier": rpg_tier,
            "defect_flags": defect_flags,
            "positive_flags": positive_flags,
            "director_note": note,
            "parity_score": parity,
            "synth_evaluated": st.get("synth_evaluated", False),
        }
        enriched_all.append(merged)
        tier_counts[merged["tier"]] = tier_counts.get(merged["tier"], 0) + 1

        if not is_skipped:
            rk = (merged["slot_id"], merged["round_number"])
            slot_round_counts[rk] = slot_round_counts.get(rk, 0) + 1
            if merged["seed"] > 0:
                sk = (merged["slot_id"], merged["seed"])
                slot_seed_counts[sk] = slot_seed_counts.get(sk, 0) + 1

    for merged in enriched_all:
        merged["is_duplicate_round"] = slot_round_counts.get((merged["slot_id"], merged["round_number"]), 0) > 1
        merged["is_duplicate_seed"] = (
            merged["seed"] > 0 and slot_seed_counts.get((merged["slot_id"], merged["seed"]), 0) > 1
        )

    balance = compute_balance_summary(enriched_all, cfg)
    slot_cov = balance["slot_coverage"]

    for merged in enriched_all:
        sc = slot_cov.get(str(merged["slot_id"]), {})
        merged["slot_accepted"] = sc.get("accepted", 0)
        merged["slot_target"] = sc.get("target", 0)
        merged["slot_deficit"] = sc.get("deficit", 0)
        merged["slot_status"] = sc.get("status", "empty")

    if t_filter in TIER_SLOT_BLUEPRINTS:
        visible = [x for x in enriched_all if x["tier"] == t_filter]
    else:
        visible = enriched_all

    payload = {
        "workspace_dir": active_ws,
        "workspace_exists": ws_path.exists(),
        "total_workspace_renders": len(enriched_all),
        "tier_counts": tier_counts,
        "renders": visible,
        "balance": balance,
        "config": cfg,
    }
    _RENDERS_CACHE["time"] = now
    _RENDERS_CACHE["tier"] = t_filter
    _RENDERS_CACHE["workspace"] = active_ws
    _RENDERS_CACHE["payload"] = payload
    return payload


def _upsert_render_row(
    workspace_dir: str,
    entry: Dict[str, Any],
    updates: Dict[str, Any],
) -> Dict[str, Any]:
    """Upsert a single render row in dataset_renders preserving existing fields."""
    norm_ws = os.path.normcase(os.path.normpath(workspace_dir))
    rkey = make_render_key(workspace_dir, entry["filename"])

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT is_locked, is_skipped, rpg_tier, defect_flags, positive_flags, director_note, synth_evaluated
        FROM dataset_renders WHERE render_key = ?
        """,
        (rkey,),
    )
    row = cur.fetchone()
    state = {
        "is_locked": bool(row[0]) if row else False,
        "is_skipped": bool(row[1]) if row else False,
        "rpg_tier": (row[2] or "") if row else "",
        "defect_flags": json.loads(row[3] or "[]") if row else [],
        "positive_flags": json.loads(row[4] or "[]") if row else [],
        "director_note": (row[5] or "") if row else "",
        "synth_evaluated": bool(row[6]) if row else False,
    }
    state.update(updates)

    cur.execute(
        """
        INSERT INTO dataset_renders (
            render_key, workspace_dir, filename, slot_id, slot_in_tier, round_number,
            tier, seed, set_id, set_name, rpg_tier, is_locked, is_skipped,
            defect_flags, positive_flags, director_note, composite_parity_score, dermal_pore_score,
            rg_color_ratio, synth_evaluated, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(render_key) DO UPDATE SET
            slot_id=excluded.slot_id,
            slot_in_tier=excluded.slot_in_tier,
            round_number=excluded.round_number,
            tier=excluded.tier,
            rpg_tier=excluded.rpg_tier,
            is_locked=excluded.is_locked,
            is_skipped=excluded.is_skipped,
            defect_flags=excluded.defect_flags,
            positive_flags=excluded.positive_flags,
            director_note=excluded.director_note,
            synth_evaluated=excluded.synth_evaluated,
            updated_at=CURRENT_TIMESTAMP
        """,
        (
            rkey,
            norm_ws,
            entry["filename"],
            entry["slot_id"],
            entry["slot_in_tier"],
            entry["round_number"],
            entry["tier"],
            entry["seed"],
            entry["set_id"],
            entry["set_name"],
            state["rpg_tier"],
            1 if state["is_locked"] else 0,
            1 if state["is_skipped"] else 0,
            json.dumps(state["defect_flags"]),
            json.dumps(state["positive_flags"]),
            state["director_note"],
            entry["parity_score"],
            entry["dermal_pore_score"],
            entry["rg_color_ratio"],
            1 if state["synth_evaluated"] else 0,
        ),
    )
    conn.commit()
    conn.close()
    invalidate_cache()
    return state


def _find_entry_on_disk(workspace_dir: str, filename: str) -> Dict[str, Any]:
    ws_path = Path(workspace_dir)
    png_path = ws_path / filename
    if not png_path.exists():
        raise HTTPException(status_code=404, detail=f"Render not found on disk: {filename}")
    meta_path = ws_path / f"{png_path.stem}.meta.json"
    meta_data = None
    if meta_path.exists():
        try:
            meta_data = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            meta_data = None
    return parse_render_entry(ws_path, png_path, meta_data)


@app.post("/api/rate_render")
def rate_render(body: dict = Body(...)):
    """Set RPG tier (S/A/B/C/F). Respects Soft Quota Guard when auto-accepting S."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    filename = str(body.get("filename") or "").strip()
    raw_tier = str(body.get("rpg_tier") or body.get("tier") or "").upper().strip()
    rpg_tier = raw_tier if raw_tier in ("S", "A", "B", "C", "F") else ""
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    entry = _find_entry_on_disk(ws, filename)
    updates: Dict[str, Any] = {"rpg_tier": rpg_tier, "synth_evaluated": False}
    quota_warning = None

    if rpg_tier == "F":
        updates["is_locked"] = False
    elif rpg_tier == "C":
        updates["is_locked"] = False
    elif rpg_tier == "S":
        # Auto-accept S only if slot still has room under its target quota
        feed = get_renders(tier="ALL", workspace_dir=ws)
        sc = feed["balance"]["slot_coverage"].get(str(entry["slot_id"]), {})
        if sc.get("accepted", 0) < sc.get("target", 0):
            updates["is_locked"] = True
            updates["is_skipped"] = False
        else:
            quota_warning = f"Slot #{entry['slot_id']} is already full ({sc.get('accepted', 0)}/{sc.get('target', 0)}). Rated S without overfilling."

    state = _upsert_render_row(ws, entry, updates)
    return {"status": "ok", "filename": filename, "state": state, "quota_warning": quota_warning}


@app.post("/api/lock_render")
def lock_render(body: dict = Body(...)):
    """Toggle Accepted/Locked state with Soft Quota Guard."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    filename = str(body.get("filename") or "").strip()
    force = bool(body.get("force", False))
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    entry = _find_entry_on_disk(ws, filename)
    feed = get_renders(tier="ALL", workspace_dir=ws)
    target_item = next((x for x in feed["renders"] if x["filename"] == filename), None)
    currently_locked = bool(target_item and target_item["is_locked"])

    if currently_locked:
        state = _upsert_render_row(ws, entry, {"is_locked": False})
        return {"status": "unlocked", "filename": filename, "state": state}

    sc = feed["balance"]["slot_coverage"].get(str(entry["slot_id"]), {})
    accepted_now = int(sc.get("accepted", 0))
    target_quota = int(sc.get("target", 0))

    if accepted_now >= target_quota and not force:
        return {
            "status": "quota_full",
            "requires_confirm": True,
            "slot_id": entry["slot_id"],
            "accepted": accepted_now,
            "target": target_quota,
            "detail": f"Slot #{entry['slot_id']} already has {accepted_now}/{target_quota} accepted renders. Confirm to overfill.",
        }

    updates: Dict[str, Any] = {"is_locked": True, "is_skipped": False}
    if not (target_item and target_item.get("rpg_tier")):
        updates["rpg_tier"] = "S"
    state = _upsert_render_row(ws, entry, updates)
    return {"status": "locked", "filename": filename, "state": state}


@app.post("/api/flag_defect")
def flag_defect(body: dict = Body(...)):
    """Toggle or set structured defect tags (auto-marks F and unlocks)."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    filename = str(body.get("filename") or "").strip()
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    entry = _find_entry_on_disk(ws, filename)
    norm_ws = os.path.normcase(os.path.normpath(ws))
    rkey = make_render_key(ws, filename)

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT defect_flags FROM dataset_renders WHERE render_key = ?", (rkey,))
    row = cur.fetchone()
    conn.close()
    existing_flags = json.loads(row[0] or "[]") if row else []

    if "flags" in body and isinstance(body["flags"], list):
        new_flags = [str(f) for f in body["flags"] if str(f).strip()]
    elif "toggle_flag" in body:
        tag = str(body["toggle_flag"]).strip()
        if tag in existing_flags:
            new_flags = [f for f in existing_flags if f != tag]
        else:
            new_flags = existing_flags + [tag]
    else:
        new_flags = existing_flags

    updates: Dict[str, Any] = {"defect_flags": new_flags}
    if new_flags and body.get("auto_skip", False):
        updates["is_skipped"] = True

    state = _upsert_render_row(ws, entry, updates)
    return {"status": "ok", "filename": filename, "state": state}


@app.post("/api/flag_positive")
def flag_positive(body: dict = Body(...)):
    """Toggle or set structured positive comment tags without altering lock or tier."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    filename = str(body.get("filename") or "").strip()
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    entry = _find_entry_on_disk(ws, filename)
    rkey = make_render_key(ws, filename)

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT positive_flags FROM dataset_renders WHERE render_key = ?", (rkey,))
    row = cur.fetchone()
    conn.close()
    existing_flags = json.loads(row[0] or "[]") if row else []

    if "flags" in body and isinstance(body["flags"], list):
        new_flags = [str(f) for f in body["flags"] if str(f).strip()]
    elif "toggle_flag" in body:
        tag = str(body["toggle_flag"]).strip()
        if tag in existing_flags:
            new_flags = [f for f in existing_flags if f != tag]
        else:
            new_flags = existing_flags + [tag]
    else:
        new_flags = existing_flags

    state = _upsert_render_row(ws, entry, {"positive_flags": new_flags})
    return {"status": "ok", "filename": filename, "state": state}


@app.post("/api/skip_render")
def skip_render(body: dict = Body(...)):
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    filename = str(body.get("filename") or "").strip()
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    entry = _find_entry_on_disk(ws, filename)
    rkey = make_render_key(ws, filename)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT is_skipped FROM dataset_renders WHERE render_key = ?", (rkey,))
    row = cur.fetchone()
    conn.close()

    next_skip = not bool(row[0]) if row else True
    updates = {"is_skipped": next_skip}
    if next_skip:
        updates["is_locked"] = False
    state = _upsert_render_row(ws, entry, updates)
    return {"status": "skipped" if next_skip else "unskipped", "filename": filename, "state": state}


@app.post("/api/save_note")
def save_note(body: dict = Body(...)):
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    filename = str(body.get("filename") or "").strip()
    note = str(body.get("director_note") or "")
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename")
    entry = _find_entry_on_disk(ws, filename)
    state = _upsert_render_row(ws, entry, {"director_note": note})
    return {"status": "saved", "filename": filename, "state": state}


@app.post("/api/auto_fill_slots")
def auto_fill_slots(body: dict = Body(default={})):
    """Auto-accept top S/A candidates for underfilled slots, preferring distinct rounds."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    tiers_allowed = set(body.get("allowed_rpg_tiers") or ["S", "A"])
    target_tier = body.get("tier")

    feed = get_renders(tier="ALL", workspace_dir=ws)
    renders = feed["renders"]
    slot_cov = feed["balance"]["slot_coverage"]

    rpg_priority = {"S": 3, "A": 2, "B": 1}
    filled_count = 0
    touched_slots: List[int] = []

    for sid_str, sc in slot_cov.items():
        sid = int(sid_str)
        if target_tier and target_tier != "ALL" and sc["tier"] != target_tier:
            continue
        deficit = int(sc["deficit"])
        if deficit <= 0:
            continue

        existing_rounds = {
            r["round_number"]
            for r in renders
            if r["slot_id"] == sid and r["is_locked"] and not r["is_skipped"]
        }
        candidates = [
            r
            for r in renders
            if r["slot_id"] == sid
            and not r["is_locked"]
            and not r["is_skipped"]
            and (r["rpg_tier"] in tiers_allowed)
            and len(r.get("defect_flags") or []) == 0
        ]
        # Prefer unique round first, then RPG tier S > A, then parity score
        candidates.sort(
            key=lambda r: (
                0 if r["round_number"] not in existing_rounds else 1,
                -rpg_priority.get(r["rpg_tier"], 0),
                -float(r["parity_score"] or 0.0),
            )
        )

        taken = 0
        for cand in candidates:
            if taken >= deficit:
                break
            entry = _find_entry_on_disk(ws, cand["filename"])
            _upsert_render_row(ws, entry, {"is_locked": True, "is_skipped": False})
            existing_rounds.add(cand["round_number"])
            taken += 1
            filled_count += 1
        if taken > 0:
            touched_slots.append(sid)

    return {
        "status": "ok",
        "filled_count": filled_count,
        "touched_slots": touched_slots,
        "message": f"Auto-accepted {filled_count} candidate(s) across {len(touched_slots)} underfilled slot(s).",
    }


@app.post("/api/purge_rejected")
def purge_rejected(body: dict = Body(default={})):
    """Delete files on disk ONLY for B/C/F-tier/mutated/skipped renders (never accepted ones)."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    ws_path = Path(ws)
    if not ws_path.exists():
        raise HTTPException(status_code=404, detail="Workspace directory not found")

    feed = get_renders(tier="ALL", workspace_dir=ws)
    targets = [
        r
        for r in feed["renders"]
        if not r["is_locked"]
        and (r["is_skipped"] or r["rpg_tier"] in ("B", "C", "F"))
    ]

    deleted_renders = 0
    deleted_files = 0
    norm_ws = os.path.normcase(os.path.normpath(ws))
    conn = get_db()
    cur = conn.cursor()

    for r in targets:
        fname = r["filename"]
        stem = Path(fname).stem
        candidates = [
            ws_path / fname,
            ws_path / f"{stem}.meta.json",
            ws_path / f"{stem}.txt",
            ws_path / "crops" / r.get("crop_filename", f"crop_{fname}"),
            ws_path / "crops" / f"crop_{fname}",
        ]
        # Also remove raw ComfyUI numbered copy if present
        for extra in ws_path.glob(f"{stem}_*.png"):
            candidates.append(extra)

        removed_any = False
        for p in candidates:
            if p.exists() and p.is_file():
                try:
                    p.unlink()
                    deleted_files += 1
                    removed_any = True
                except Exception:
                    pass
        if removed_any:
            deleted_renders += 1
        cur.execute(
            "DELETE FROM dataset_renders WHERE workspace_dir = ? AND filename = ?",
            (norm_ws, fname),
        )

    conn.commit()
    conn.close()
    invalidate_cache()
    return {
        "status": "ok",
        "deleted_renders": deleted_renders,
        "deleted_files": deleted_files,
        "message": f"Purged {deleted_renders} rejected/mutated render(s) ({deleted_files} files removed).",
    }


def _load_base_prompt_graph(workflow_mode: str = "standard") -> Optional[dict]:
    """Load selected Phase 1 API prompt graph ('standard' or 'facedetailer'), falling back to ComfyUI history."""
    mode = str(workflow_mode or "standard").strip().lower()
    tpl_path = API_PROMPT_TEMPLATE_FACEDETAILER_PATH if mode == "facedetailer" else API_PROMPT_TEMPLATE_PATH
    if tpl_path.exists():
        try:
            return json.loads(tpl_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    try:
        req = urllib.request.Request(f"{COMFY_URL}/history", headers={"User-Agent": "Vespera450DatasetStudio"})
        with _LOCAL_OPENER.open(req, timeout=2.5) as resp:
            hist = json.loads(resp.read().decode("utf-8"))
        if isinstance(hist, dict):
            for pid in reversed(list(hist.keys())):
                p_item = hist[pid].get("prompt")
                if p_item and len(p_item) >= 3 and isinstance(p_item[2], dict):
                    cand = p_item[2]
                    if any(n.get("class_type") == "ZITMatrixSequencerNode" for n in cand.values()):
                        return copy.deepcopy(cand)
    except Exception:
        pass
    return None


def _dispatch_slot_jobs_to_comfy(
    jobs: List[int],
    renders: List[Dict[str, Any]],
    ws_path: Path,
    workflow_mode: str = "standard",
    exploration_mode: str = "Bypass Sets (Use Raw Tier Recipe)",
) -> int:
    """Queue a list of slot IDs in ComfyUI using the locked Global Stack recipe."""
    base_graph = _load_base_prompt_graph(workflow_mode=workflow_mode)
    if not base_graph:
        raise HTTPException(status_code=500, detail="No ZITMatrixSequencerNode workflow in ComfyUI history or template.")

    max_round_by_slot: Dict[int, int] = {}
    max_seed = 100
    for r in renders:
        sid = int(r["slot_id"])
        max_round_by_slot[sid] = max(max_round_by_slot.get(sid, 0), int(r["round_number"] or 0))
        max_seed = max(max_seed, int(r["seed"] or 0))

    ws_path.mkdir(parents=True, exist_ok=True)
    recipe_data = load_dataset_recipes()
    if recipe_data.get("global_stack"):
        _sync_global_stack_across_tiers(recipe_data, recipe_data["global_stack"])
    recipe_str = json.dumps(recipe_data) if recipe_data else ""

    for _, ninfo in base_graph.items():
        ctype = ninfo.get("class_type", "")
        inputs = ninfo.get("inputs", {})
        if ctype == "ZITHyperLoRALoader":
            if recipe_str and "live_recipe_json" in inputs:
                inputs["live_recipe_json"] = recipe_str
            inputs["weight_jitter_bracket"] = 0.0
            if "tier_override" in inputs:
                inputs["tier_override"] = "Auto (From Tag)"
            if "set_exploration_mode" in inputs:
                inputs["set_exploration_mode"] = exploration_mode
        elif ctype == "ZITPromptCaptionCompilerNode":
            if "output_subfolder" in inputs:
                inputs["output_subfolder"] = ws_path.name
        elif ctype == "ZITBiometricCullingGateNode":
            if "custom_output_dir" in inputs:
                inputs["custom_output_dir"] = str(ws_path)

    seed_fields: List[tuple] = []
    for nid, ninfo in base_graph.items():
        inputs = ninfo.get("inputs", {})
        ctype = ninfo.get("class_type", "")
        if "seed" in inputs and isinstance(inputs["seed"], int):
            seed_fields.append((nid, "seed"))
        if "master_seed" in inputs and isinstance(inputs["master_seed"], int):
            seed_fields.append((nid, "master_seed"))
        if ctype == "PrimitiveNode" and "value" in inputs and isinstance(inputs["value"], int):
            seed_fields.append((nid, "value"))

    queued = 0
    slot_round_cursor = dict(max_round_by_slot)
    next_seed = max_seed + 1

    try:
        for sid in jobs:
            p_graph = copy.deepcopy(base_graph)
            next_round = slot_round_cursor.get(sid, 0) + 1
            slot_round_cursor[sid] = next_round
            this_seed = next_seed
            next_seed += 1

            for nid, fld in seed_fields:
                p_graph[nid]["inputs"][fld] = this_seed

            for _, ninfo in p_graph.items():
                if ninfo.get("class_type") == "ZITMatrixSequencerNode":
                    inp = ninfo.get("inputs", {})
                    inp["sweep_mode"] = "🎲 Single Slot Direct Index"
                    inp["direct_slot_index"] = sid
                    inp["starting_round"] = next_round

            req = urllib.request.Request(
                f"{COMFY_URL}/prompt",
                data=json.dumps({"prompt": p_graph, "client_id": "vespera_450_studio"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with _LOCAL_OPENER.open(req, timeout=5.0) as resp:
                resp.read()
                queued += 1
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace") if hasattr(exc, "read") else str(exc)
        raise HTTPException(status_code=502, detail=f"ComfyUI rejected prompt (HTTP {exc.code}): {err_body}")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to reach ComfyUI at {COMFY_URL}: {exc}")

    return queued


@app.post("/api/save_global_stack")
def save_global_stack(body: dict = Body(...)):
    """Save one unified LoRA stack and mirror it identically across T1-T5."""
    loras = body.get("loras")
    if not isinstance(loras, list):
        raise HTTPException(status_code=400, detail="Expected 'loras' list in request body.")
    recipe_data = load_dataset_recipes()
    _sync_global_stack_across_tiers(recipe_data, loras)
    save_dataset_recipes(recipe_data)
    return {
        "status": "ok",
        "global_stack": recipe_data["global_stack"],
        "recipe": recipe_data,
        "message": f"Saved Unified Global Stack ({len(recipe_data['global_stack'])} LoRAs) across T1–T5!",
    }


@app.post("/api/queue_parity_test")
def queue_parity_test(body: dict = Body(default={})):
    """Queue representative slots across T1-T5, or half of each tier (T1:7, T2:5, T3:7, T4:5, T5:7 = 31)."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    ws_path = Path(ws)
    mode = str(body.get("mode") or "").strip().lower()
    workflow_mode = str(body.get("workflow_mode") or cfg.get("workflow_mode") or "standard").strip().lower()

    if mode == "half_tiers":
        jobs = [
            0, 2, 4, 7, 9, 11, 14,
            15, 17, 19, 21, 24,
            25, 27, 29, 32, 34, 36, 39,
            40, 42, 44, 46, 49,
            50, 52, 54, 57, 59, 61, 64,
        ]
    else:
        per_tier = max(1, min(3, int(body.get("per_tier", 1))))
        rep_slots_by_tier = {
            "T1": [0, 2, 5],
            "T2": [15, 17, 20],
            "T3": [25, 27, 30],
            "T4": [40, 42, 45],
            "T5": [50, 52, 55],
        }
        jobs = []
        for t in ("T1", "T2", "T3", "T4", "T5"):
            jobs.extend(rep_slots_by_tier[t][:per_tier])

    feed = get_renders(tier="ALL", workspace_dir=ws)
    queued = _dispatch_slot_jobs_to_comfy(
        jobs=jobs,
        renders=feed["renders"],
        ws_path=ws_path,
        workflow_mode=workflow_mode,
        exploration_mode="Bypass Sets (Use Raw Tier Recipe)",
    )
    label = "Half-Tier Sweep (T1:7, T2:5, T3:7, T4:5, T5:7)" if mode == "half_tiers" else "cross-tier parity test render(s)"
    return {
        "status": "queued",
        "queued": queued,
        "jobs": jobs,
        "workspace_dir": ws,
        "message": f"Queued {queued} {label} into {ws_path.name}!",
    }


@app.post("/api/queue_deficit_comfy")
def queue_deficit_comfy(body: dict = Body(default={})):
    """Compute exact per-slot deficits and queue ONLY needed slots in ComfyUI."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    ws_path = Path(ws)
    tier_filter = body.get("tier")
    explicit_slots = body.get("slot_ids")
    max_queue = max(1, min(500, int(body.get("max_queue", 60))))
    dry_run = bool(body.get("dry_run", False))

    feed = get_renders(tier="ALL", workspace_dir=ws)
    slot_cov = feed["balance"]["slot_coverage"]
    renders = feed["renders"]

    # Build deficit queue plan: [(slot_id, count_needed), ...]
    plan: List[Dict[str, Any]] = []
    for sid in range(65):
        sc = slot_cov.get(str(sid))
        if not sc or sc["deficit"] <= 0:
            continue
        if tier_filter and tier_filter != "ALL" and sc["tier"] != tier_filter:
            continue
        if explicit_slots and sid not in explicit_slots:
            continue
        plan.append({"slot_id": sid, "tier": sc["tier"], "need": sc["deficit"], "name": sc["name"]})

    if not plan:
        return {"status": "complete", "queued": 0, "plan": [], "message": "No underfilled slots match your selection!"}

    # Round-robin fill up to max_queue:
    # Phase 1: cover each slot's deficit fairly round-robin
    # Phase 2: if max_queue > total_deficit, keep cycling round-robin for extra variations
    jobs: List[int] = []
    rem = {item["slot_id"]: item["need"] for item in plan}
    while len(jobs) < max_queue and any(v > 0 for v in rem.values()):
        for item in plan:
            if len(jobs) >= max_queue:
                break
            sid = item["slot_id"]
            if rem[sid] > 0:
                jobs.append(sid)
                rem[sid] -= 1

    while len(jobs) < max_queue:
        for item in plan:
            if len(jobs) >= max_queue:
                break
            jobs.append(item["slot_id"])

    counts = {}
    for sid in jobs:
        counts[sid] = counts.get(sid, 0) + 1
    for item in plan:
        item["queued_count"] = counts.get(item["slot_id"], 0)

    if dry_run:
        return {
            "status": "dry_run",
            "total_deficit": sum(p["need"] for p in plan),
            "queued": len(jobs),
            "plan": plan,
            "jobs": jobs,
            "workspace_dir": ws,
        }

    workflow_mode = str(body.get("workflow_mode") or cfg.get("workflow_mode") or "standard").strip().lower()
    exploration_mode = str(body.get("exploration_mode") or "Bypass Sets (Use Raw Tier Recipe)")
    queued = _dispatch_slot_jobs_to_comfy(
        jobs=jobs,
        renders=renders,
        ws_path=ws_path,
        workflow_mode=workflow_mode,
        exploration_mode=exploration_mode,
    )

    return {
        "status": "queued",
        "queued": queued,
        "total_deficit": sum(p["need"] for p in plan),
        "plan": plan,
        "workspace_dir": ws,
        "message": f"Queued {queued} targeted deficit render(s) across {len(plan)} slot(s) into {ws_path.name}!",
    }


def _set_synth_stage(stage: str) -> None:
    _SYNTH_STATE["running"] = (stage != "Idle")
    _SYNTH_STATE["stage"] = stage
    _SYNTH_STATE["updated_at"] = time.time()


@app.get("/api/synthesis_status")
def get_synthesis_status():
    dossier = {}
    if DATASET_DOSSIER_PATH.exists():
        try:
            dossier = json.loads(DATASET_DOSSIER_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "running": _SYNTH_STATE["running"],
        "stage": _SYNTH_STATE["stage"],
        "updated_at": _SYNTH_STATE["updated_at"],
        "dossier": dossier,
    }


@app.get("/api/recipe_telemetry")
def get_recipe_telemetry():
    """Return dedicated 450-dataset recipes, available ZIT LoRAs, and latest dossier."""
    recipe = load_dataset_recipes()
    catalog = recipe_core.get_tagged_lora_catalog()
    avail = sorted({n for names in catalog.values() for n in names})
    dossier = {}
    if DATASET_DOSSIER_PATH.exists():
        try:
            dossier = json.loads(DATASET_DOSSIER_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "recipe": recipe,
        "available_loras": avail,
        "active_vision_model": recipe_core.get_available_vision_model(),
        "dossier": dossier,
    }


@app.post("/api/synthesize_and_queue")
def synthesize_and_queue(body: dict = Body(default={})):
    """Evaluate rated/quick-tagged renders with Vision + Reasoning AI, evolve Set A/B/C in
    data/dataset_450_recipes.json, optionally purge F/Skipped, and queue deficit slots."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    ws_path = Path(ws)
    req_tier = str(body.get("active_tier") or "AUTO").upper().strip()
    guidance_notes = str(body.get("guidance_notes") or "").strip()
    mutation_mode = str(body.get("mutation_mode") or "balanced").strip()
    preferred_text_model = body.get("text_model") or "hermes3:8b"
    lora_pins = body.get("lora_pins") or {}
    inject_loras = body.get("inject_loras") or []
    auto_purge = bool(body.get("auto_purge_rejected", False))
    auto_queue = bool(body.get("auto_queue", True))
    max_queue = max(1, min(200, int(body.get("max_queue", 45))))
    workflow_mode = str(body.get("workflow_mode") or cfg.get("workflow_mode") or "standard").strip().lower()
    explicit_slots = body.get("slot_ids")

    feed = get_renders(tier="ALL", workspace_dir=ws)
    renders = feed["renders"]
    tier_balance = feed["balance"]["tier_balance"]

    # Resolve target tier (ALL = cross-tier unified parity evaluation, or explicit T1..T5)
    if req_tier in TIER_SLOT_BLUEPRINTS:
        active_tier = req_tier
        tier_items = [r for r in renders if r["tier"] == active_tier and not r["is_skipped"]]
    else:
        active_tier = "ALL"
        tier_items = [r for r in renders if not r["is_skipped"]]

    recipe_data = load_dataset_recipes()
    if recipe_data.get("global_stack"):
        _sync_global_stack_across_tiers(recipe_data, recipe_data["global_stack"])
    seed_tier_key = active_tier if active_tier in TIER_SLOT_BLUEPRINTS else "T1"
    tier_def = copy.deepcopy(recipe_data.setdefault("tiers", {}).setdefault(seed_tier_key, {"sets": {}, "loras": []}))

    if not tier_items:
        q_res = None
        if auto_queue:
            q_res = queue_deficit_comfy({
                "workspace_dir": ws,
                "tier": None if active_tier == "ALL" else active_tier,
                "slot_ids": explicit_slots,
                "max_queue": max_queue,
                "exploration_mode": "Bypass Sets (Use Raw Tier Recipe)",
                "workflow_mode": workflow_mode,
            })
        return {
            "status": "queued_only",
            "active_tier": active_tier,
            "message": f"No active renders in {active_tier} to evaluate; queued deficit slots directly.",
            "queue_result": q_res,
        }

    # Evaluate ONLY newly ranked, not-yet-evaluated renders (skip already-evaluated ones)
    eval_items = [
        it for it in tier_items
        if (it.get("rpg_tier") in ("S", "A", "B", "C", "F") or it.get("is_locked"))
        and not it.get("synth_evaluated")
    ]

    if not eval_items:
        purge_res = purge_rejected({"workspace_dir": ws}) if auto_purge else None
        q_res = None
        if auto_queue:
            q_res = queue_deficit_comfy({
                "workspace_dir": ws,
                "tier": None if active_tier == "ALL" else active_tier,
                "slot_ids": explicit_slots,
                "max_queue": max_queue,
                "exploration_mode": "Bypass Sets (Use Raw Tier Recipe)",
                "workflow_mode": workflow_mode,
            })
        return {
            "status": "queued_only" if auto_queue else "no_new_ranked",
            "active_tier": active_tier,
            "message": (
                f"No newly ranked unevaluated renders in {active_tier}; skipped re-evaluation."
                + (f" {q_res.get('message', '')}" if q_res else "")
            ),
            "purge_result": purge_res,
            "queue_result": q_res,
        }

    # Combine quick-tags (positive + negative) and director_note into rich critiques
    card_critiques: List[str] = []
    for it in eval_items:
        parts: List[str] = []
        pos_tags = it.get("positive_flags") or []
        neg_tags = it.get("defect_flags") or []
        d_note = (it.get("director_note") or "").strip()
        if pos_tags:
            parts.append("LIKE: " + ", ".join(pos_tags))
        if neg_tags:
            parts.append("DEFECTS: " + ", ".join(neg_tags))
        if d_note:
            parts.append(d_note)
        combined = " | ".join(parts)
        it["_combined_critique"] = combined
        if combined:
            card_critiques.append(f"[{it.get('tier', 'T1')} Slot #{it['slot_id']}] ({it.get('rpg_tier') or 'Unrated'}): {combined}")

    guidance_sections = [s for s in (guidance_notes, ("DIRECTOR CARD CRITIQUES:\n" + "\n".join(card_critiques)) if card_critiques else "") if s]
    effective_guidance = "\n\n".join(guidance_sections)

    top_items = [it for it in eval_items if it["rpg_tier"] in ("S", "A") or it["is_locked"]]
    bottom_items = [it for it in eval_items if not it["is_locked"] and it["rpg_tier"] in ("C", "F")]
    middle_items = [it for it in eval_items if it not in top_items and it not in bottom_items and (it["rpg_tier"] == "B" or it["_combined_critique"])]

    # Set A/B/C Fitness Leaderboard
    tier_weights = {"S": 4.0, "A": 3.0, "B": 2.0, "C": 1.0, "F": 0.0}
    set_stats: Dict[str, Dict[str, Any]] = {}
    for it in tier_items:
        sid = it.get("set_id") or "default"
        st = set_stats.setdefault(sid, {"name": it.get("set_name", sid), "scores": [], "tiers": {"S": 0, "A": 0, "B": 0, "C": 0, "F": 0}})
        rt = it.get("rpg_tier", "")
        if rt in tier_weights:
            st["scores"].append(tier_weights[rt])
            st["tiers"][rt] += 1

    leaderboard_lines = []
    for sid, sinfo in sorted(set_stats.items(), key=lambda kv: (sum(kv[1]["scores"]) / len(kv[1]["scores"])) if kv[1]["scores"] else 0, reverse=True):
        avg_s = round(sum(sinfo["scores"]) / len(sinfo["scores"]), 2) if sinfo["scores"] else 0.0
        tc = sinfo["tiers"]
        leaderboard_lines.append(f"Set '{sid}' ({sinfo['name']}): Fitness {avg_s}/4.0 [S:{tc['S']}, A:{tc['A']}, B:{tc['B']}, C:{tc['C']}, F:{tc['F']}]")
    leaderboard_text = "\n".join(leaderboard_lines)

    pinned_lora_names = {n for n, st in lora_pins.items() if st == "pin"}
    banned_lora_names = {n for n, st in lora_pins.items() if st == "ban"}

    try:
        _set_synth_stage(f"Vision + Reasoning AI evaluating {active_tier} ({len(eval_items)} new renders)")
        vision_model = recipe_core.get_available_vision_model()
        text_model = vision_synthesis.pick_text_model(vision_model, preferred_text_model)
        catalog = recipe_core.get_tagged_lora_catalog()
        if banned_lora_names:
            for cat, names in catalog.items():
                catalog[cat] = [n for n in names if n not in banned_lora_names]

        char_sheet = {}
        for cp in (recipe_core.EVOLVED_CHAR_PATH, recipe_core.BASE_CHAR_PATH):
            if cp.exists():
                try:
                    char_sheet = json.loads(cp.read_text(encoding="utf-8"))
                    break
                except Exception:
                    pass

        dossier = vision_synthesis.run_synthesis(
            items_top=top_items,
            items_middle=middle_items,
            items_bottom=bottom_items,
            director_guidance=effective_guidance,
            tier_def=tier_def,
            active_tier=active_tier,
            leaderboard_text=leaderboard_text,
            char_sheet=char_sheet,
            catalog=catalog,
            vision_model=vision_model,
            text_model=text_model,
            crops_dir=ws_path / "crops",
            vault_crops_dir=recipe_core.GOLDEN_ANCHOR_DIR / active_tier / "crops",
            workspace_dir=ws_path,
            pinned_loras=pinned_lora_names,
            banned_loras=banned_lora_names,
            mutation_mode=mutation_mode,
            phase1_mode=True,
            progress_cb=_set_synth_stage,
        )

        # Apply slider adjustments + LoRA swaps + director guidance + pin/ban/inject to DATASET_RECIPE_PATH
        sets_dict = tier_def.get("sets", {})
        pinned_snapshot = {
            (sk, l["lora"]): (l.get("strength_model"), l.get("strength_clip"))
            for sk, sv in sets_dict.items()
            for l in sv.get("loras", [])
            if l.get("lora") in pinned_lora_names
        }

        for adj in dossier.get("slider_adjustments", []):
            t_set = adj.get("set", tier_def.get("active_set", "set_a"))
            t_lora = adj.get("lora", "")
            new_str = float(adj.get("new_strength", 0.0))
            if t_set in sets_dict:
                for l_entry in sets_dict[t_set].get("loras", []):
                    if t_lora in l_entry.get("lora", "") or l_entry.get("lora", "") in t_lora:
                        l_entry["strength_model"] = round(new_str, 2)
                        l_entry["strength_clip"] = round(new_str * 0.5, 2)

        if mutation_mode != "micro":
            for swap in dossier.get("lora_swaps", []):
                t_set = swap.get("set", "set_c")
                new_l = (swap.get("new_lora") or "").strip()
                old_l = (swap.get("old_lora") or "").strip()
                m_str = float(swap.get("strength_model", 0.25))
                c_str = float(swap.get("strength_clip", round(m_str * 0.5, 2)))
                role_desc = swap.get("role", "exploratory LoRA mutation")
                if old_l and new_l and old_l.lower() == new_l.lower():
                    continue
                if t_set in sets_dict and new_l and new_l not in banned_lora_names:
                    cur_loras = sets_dict[t_set].get("loras", [])
                    if any((x.get("lora") or "").lower() == new_l.lower() for x in cur_loras):
                        continue
                    swapped = False
                    for entry in cur_loras:
                        if entry.get("lora") in pinned_lora_names:
                            continue
                        if old_l and (old_l.lower() in entry.get("lora", "").lower() or entry.get("lora", "").lower() in old_l.lower()):
                            entry.update({"lora": new_l, "strength_model": m_str, "strength_clip": c_str, "role": role_desc})
                            swapped = True
                            break
                    if not swapped and len(cur_loras) < recipe_core.MAX_HELPER_LORAS:
                        cur_loras.append({"lora": new_l, "strength_model": m_str, "strength_clip": c_str, "enabled": True, "role": role_desc})

        if effective_guidance or mutation_mode == "wild":
            used_pool: set = set()
            exclude_pool = set(banned_lora_names)
            for s_idx, (_, s_val) in enumerate(sets_dict.items()):
                s_val["loras"] = recipe_core.parse_and_apply_director_guidance(
                    effective_guidance,
                    tier_def,
                    s_val.get("loras", []),
                    "set_a",
                    used_pool=used_pool,
                    exclude_pool=exclude_pool,
                    set_index=s_idx,
                    pinned_loras=pinned_lora_names,
                )

        for (sk, ln), (m_s, c_s) in pinned_snapshot.items():
            for l_entry in sets_dict.get(sk, {}).get("loras", []):
                if l_entry.get("lora") == ln:
                    l_entry["strength_model"], l_entry["strength_clip"] = m_s, c_s

        for ln in inject_loras:
            for sv in sets_dict.values():
                ls = sv.get("loras", [])
                if ls and not any(x.get("lora") == ln for x in ls):
                    ls[-1] = {"lora": ln, "strength_model": 0.25, "strength_clip": 0.12, "enabled": True, "role": "director-injected LoRA"}

        for sk, sv in sets_dict.items():
            sv["loras"] = recipe_core.deduplicate_lora_stack(sv.get("loras", []))

        win_set = dossier.get("winning_set_recommendation")
        if win_set in sets_dict:
            chosen_loras = sets_dict[win_set].get("loras", [])
        else:
            chosen_loras = sets_dict.get("set_a", {}).get("loras", tier_def.get("loras", []))

        _sync_global_stack_across_tiers(recipe_data, chosen_loras)
        save_dataset_recipes(recipe_data)
        DATASET_DOSSIER_PATH.write_text(json.dumps(dossier, indent=2), encoding="utf-8")

        # Mark newly evaluated renders as synth_evaluated = 1 so future runs skip them
        if eval_items:
            conn_mark = get_db()
            cur_mark = conn_mark.cursor()
            for ev in eval_items:
                cur_mark.execute(
                    "UPDATE dataset_renders SET synth_evaluated = 1 WHERE render_key = ?",
                    (make_render_key(ws, ev["filename"]),),
                )
            conn_mark.commit()
            conn_mark.close()

        purge_res = purge_rejected({"workspace_dir": ws}) if auto_purge else None
        queue_res = None
        if auto_queue:
            queue_res = queue_deficit_comfy({
                "workspace_dir": ws,
                "tier": None if active_tier == "ALL" else active_tier,
                "slot_ids": explicit_slots,
                "max_queue": max_queue,
                "exploration_mode": "Bypass Sets (Use Raw Tier Recipe)",
                "workflow_mode": workflow_mode,
            })

        return {
            "status": "success",
            "active_tier": active_tier,
            "vision_model": vision_model,
            "text_model": text_model,
            "dossier": dossier,
            "purge_result": purge_res,
            "queue_result": queue_res,
            "message": f"Synthesized Unified Global Stack ({active_tier}) via {vision_model} + {text_model} and synced across T1–T5!" + (f" {queue_res.get('message', '')}" if queue_res else ""),
        }
    finally:
        _set_synth_stage("Idle")


def _caption_worker(staging_path: Path, trigger_prefix: str, overwrite: bool) -> None:
    """Run scripts/run_joycaption_folder.py and stream logs into _CAPTION_JOB."""
    cmd = [
        sys.executable,
        str(JOYCAPTION_SCRIPT),
        "--target-dir",
        str(staging_path),
        "--trigger",
        trigger_prefix,
    ]
    if overwrite:
        cmd.append("--overwrite")

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(BASE_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        with _CAPTION_LOCK:
            _CAPTION_JOB["process"] = proc

        if proc.stdout is not None:
            for line in iter(proc.stdout.readline, ""):
                clean = line.rstrip("\r\n")
                if not clean:
                    continue
                with _CAPTION_LOCK:
                    _CAPTION_JOB["logs"].append(clean)
                    if len(_CAPTION_JOB["logs"]) > 200:
                        _CAPTION_JOB["logs"] = _CAPTION_JOB["logs"][-200:]
                    _CAPTION_JOB["captioned_txts"] = len(list(staging_path.glob("*.txt")))
            proc.stdout.close()

        rc = proc.wait()
        with _CAPTION_LOCK:
            _CAPTION_JOB["running"] = False
            _CAPTION_JOB["returncode"] = rc
            _CAPTION_JOB["finished_at"] = time.time()
            _CAPTION_JOB["captioned_txts"] = len(list(staging_path.glob("*.txt")))
            _CAPTION_JOB["status"] = "completed" if rc == 0 else f"error (exit {rc})"
            _CAPTION_JOB["process"] = None
    except Exception as exc:
        with _CAPTION_LOCK:
            _CAPTION_JOB["running"] = False
            _CAPTION_JOB["status"] = f"failed: {exc}"
            _CAPTION_JOB["finished_at"] = time.time()
            _CAPTION_JOB["logs"].append(f"[!] Worker exception: {exc}")
            _CAPTION_JOB["process"] = None


@app.post("/api/stage_and_caption")
def stage_and_caption(body: dict = Body(...)):
    """Copy accepted PNGs (shutil.copy2, zero hardlinks) to user staging_dir and launch JoyCaption."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    staging_dir_raw = str(body.get("staging_dir") if "staging_dir" in body else cfg.get("staging_dir", "")).strip()
    trigger_prefix = str(body.get("trigger_prefix") or cfg.get("trigger_prefix") or "vespera, ")
    force_unbalanced = bool(body.get("force_unbalanced", False))
    overwrite_captions = bool(body.get("overwrite_captions", False))
    stage_only = bool(body.get("stage_only", False))

    if not staging_dir_raw:
        raise HTTPException(
            status_code=400,
            detail="Please enter a Target Staging Folder path in the path window before staging/captioning.",
        )

    staging_path = Path(staging_dir_raw)
    ws_path = Path(ws)
    if os.path.normcase(os.path.normpath(str(staging_path))) == os.path.normcase(os.path.normpath(str(ws_path))):
        raise HTTPException(
            status_code=400,
            detail="Staging path must be a separate folder from the active sweep workspace.",
        )

    with _CAPTION_LOCK:
        if _CAPTION_JOB["running"]:
            raise HTTPException(status_code=409, detail="A JoyCaption job is already running.")

    feed = get_renders(tier="ALL", workspace_dir=ws)
    overall = feed["balance"]["overall"]
    if not overall["is_balanced"] and not force_unbalanced:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Dataset is not yet balanced at {overall['target_total']}: "
                f"Accepted={overall['accepted_total']}, Deficit={overall['deficit_total']}, Overfill={overall['overfill_total']}. "
                f"Fill all slots or enable override."
            ),
        )

    accepted = [r for r in feed["renders"] if r["is_locked"] and not r["is_skipped"]]
    if not accepted:
        raise HTTPException(status_code=400, detail="No accepted renders to stage.")

    # Persist user's staging_dir & trigger_prefix to config
    cfg["staging_dir"] = staging_dir_raw
    cfg["trigger_prefix"] = trigger_prefix
    save_config(cfg)

    staging_path.mkdir(parents=True, exist_ok=True)
    staged_files: List[str] = []
    for r in accepted:
        src_png = ws_path / r["filename"]
        if not src_png.exists():
            continue
        dst_png = staging_path / r["filename"]
        shutil.copy2(src_png, dst_png)
        staged_files.append(r["filename"])

    # Write lightweight manifest for auditability
    manifest = {
        "staged_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "source_workspace": ws,
        "staging_dir": str(staging_path),
        "staged_count": len(staged_files),
        "tier_balance": feed["balance"]["tier_balance"],
        "overall": overall,
    }
    (staging_path / "_dataset_450_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    if stage_only:
        return {
            "status": "staged",
            "staged_count": len(staged_files),
            "staging_dir": str(staging_path),
            "message": f"Staged {len(staged_files)} accepted PNG(s) to {staging_path}.",
        }

    with _CAPTION_LOCK:
        _CAPTION_JOB.update(
            {
                "running": True,
                "status": "running",
                "staging_dir": str(staging_path),
                "total_pngs": len(staged_files),
                "captioned_txts": len(list(staging_path.glob("*.txt"))),
                "started_at": time.time(),
                "finished_at": 0.0,
                "returncode": None,
                "logs": [f"[*] Staged {len(staged_files)} PNGs -> {staging_path}. Launching JoyCaption Beta One..."],
                "process": None,
            }
        )

    t = threading.Thread(
        target=_caption_worker,
        args=(staging_path, trigger_prefix, overwrite_captions),
        daemon=True,
    )
    t.start()

    return {
        "status": "started",
        "staged_count": len(staged_files),
        "staging_dir": str(staging_path),
        "message": f"Staged {len(staged_files)} PNG(s) and started JoyCaption Beta One pass!",
    }


@app.get("/api/caption_status")
def get_caption_status():
    with _CAPTION_LOCK:
        staging_dir = _CAPTION_JOB["staging_dir"]
        total = _CAPTION_JOB["total_pngs"]
        txts = _CAPTION_JOB["captioned_txts"]
        if staging_dir and Path(staging_dir).exists():
            txts = len(list(Path(staging_dir).glob("*.txt")))
            if total == 0:
                total = len(list(Path(staging_dir).glob("*.png")))
        pct = round((txts / total * 100.0) if total > 0 else 0.0, 1)
        return {
            "running": _CAPTION_JOB["running"],
            "status": _CAPTION_JOB["status"],
            "staging_dir": staging_dir,
            "total_pngs": total,
            "captioned_txts": txts,
            "pct": pct,
            "returncode": _CAPTION_JOB["returncode"],
            "logs": list(_CAPTION_JOB["logs"][-40:]),
        }


@app.post("/api/cancel_caption")
def cancel_caption():
    with _CAPTION_LOCK:
        proc = _CAPTION_JOB.get("process")
        if proc is not None and _CAPTION_JOB["running"]:
            try:
                proc.terminate()
            except Exception:
                pass
            _CAPTION_JOB["running"] = False
            _CAPTION_JOB["status"] = "cancelled"
            _CAPTION_JOB["logs"].append("[!] JoyCaption job cancelled by user.")
            return {"status": "cancelled"}
    return {"status": "idle"}


@app.get("/api/calibration/options")
def get_calibration_options():
    """Return available Vespera identity LoRAs, candidate helpers, and Stage 0/1 defaults."""
    catalog = recipe_core.get_tagged_lora_catalog()
    identity_loras = []
    if recipe_core.COMFY_LORAS_DIR.exists():
        files = sorted(
            recipe_core.COMFY_LORAS_DIR.glob("*vespera*.safetensors"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        identity_loras = [f.name for f in files]
    default_id = (
        "vespera_zit_fresh250_6000ada_v4.safetensors"
        if "vespera_zit_fresh250_6000ada_v4.safetensors" in identity_loras
        else (identity_loras[0] if identity_loras else "")
    )
    helper_cats = {}
    for cat in ("Body", "Realism", "Skin", "Photo", "Detailer"):
        if cat in catalog:
            helper_cats[cat] = sorted(catalog[cat])
    return {
        "identity_loras": identity_loras,
        "default_identity_lora": default_id,
        "helper_categories": helper_cats,
        "recommended_helpers": [
            {"lora": "Body-Skinny_Voluptuous_Slider.safetensors", "strength_model": 0.35, "strength_clip": 0.15},
            {"lora": "Realism-Rebel_Authentic.safetensors", "strength_model": 0.24, "strength_clip": 0.12},
            {"lora": "Skin-Pore_Texture_Photoreal.safetensors", "strength_model": 0.24, "strength_clip": 0.12},
            {"lora": "Photo-Raw_Realism.safetensors", "strength_model": 0.22, "strength_clip": 0.10},
        ],
        "defaults": {
            "weights": [0.75, 0.85, 1.00, 1.15],
            "fixed_seed": 1126,
            "slot_ids": [0, 17, 27, 42, 52],
            "identity_weight": 0.85,
            "output_dir": str(COMFY_OUTPUT_ROOT / "ZIT_Phase2_Workspace" / "Calibration_Stage0"),
        },
    }


def _slot_tier_name(sid: int) -> str:
    if sid < 15:
        return "T1"
    if sid < 25:
        return "T2"
    if sid < 40:
        return "T3"
    if sid < 50:
        return "T4"
    return "T5"


def _build_calibration_recipe(
    base_recipe: dict,
    identity_lora: str,
    identity_weight: float,
    helpers: List[Dict[str, Any]],
) -> dict:
    rec = copy.deepcopy(base_recipe)
    rec["master_identity"] = {
        "lora": identity_lora,
        "default_strength_model": round(identity_weight, 2),
        "default_strength_clip": round(identity_weight, 2),
        "enabled": bool(identity_lora),
        "role": "Calibration identity anchor",
    }
    _sync_global_stack_across_tiers(rec, helpers)
    return rec


@app.post("/api/calibration/queue")
def queue_calibration_run(body: dict = Body(...)):
    """Queue Stage 0 (solo weights), Stage 1 (1-by-1 helpers), or Stage 2 (synergy) into ComfyUI."""
    stage = str(body.get("stage") or "stage0").strip().lower()
    identity_lora = str(body.get("identity_lora") or "").strip()
    if not identity_lora:
        raise HTTPException(status_code=400, detail="identity_lora is required.")
    fixed_seed = int(body.get("fixed_seed", 1126))
    slot_ids = [int(s) for s in (body.get("slot_ids") or [0, 17, 27, 42, 52]) if 0 <= int(s) < 65]
    if not slot_ids:
        raise HTTPException(status_code=400, detail="At least one valid slot_id (0-64) is required.")
    out_dir = Path(str(body.get("output_dir") or (COMFY_OUTPUT_ROOT / "ZIT_Phase2_Workspace" / "Calibration_Stage0")).strip())
    out_dir.mkdir(parents=True, exist_ok=True)
    anti_burn = str(body.get("anti_burn") or "Auto Normalization (2.0 max)").strip()
    workflow_mode = str(body.get("workflow_mode") or "standard").strip().lower()

    base_graph = _load_base_prompt_graph(workflow_mode=workflow_mode)
    if not base_graph:
        raise HTTPException(status_code=500, detail="No ZITMatrixSequencerNode workflow template available.")
    base_recipe = load_dataset_recipes()

    # Determine starting round per slot from existing .meta.json in out_dir
    max_round_by_slot: Dict[int, int] = {}
    for mf in out_dir.glob("*.meta.json"):
        try:
            md = json.loads(mf.read_text(encoding="utf-8"))
            sid = int(md.get("slot_id", -1))
            rnd = int(md.get("round_number", 0))
            if sid >= 0:
                max_round_by_slot[sid] = max(max_round_by_slot.get(sid, 0), rnd)
        except Exception:
            pass

    # Build candidate configurations: [(label, id_weight, helpers_list)]
    candidates: List[tuple] = []
    if stage == "stage0":
        weights = [float(w) for w in (body.get("weights") or [0.75, 0.85, 1.00, 1.15])]
        for w in weights:
            candidates.append((f"Solo @ {w:.2f}", w, []))
    elif stage == "stage1":
        id_w = float(body.get("identity_weight", 0.85))
        helpers = body.get("helpers") or []
        if not helpers:
            raise HTTPException(status_code=400, detail="Select at least one helper LoRA for Stage 1.")
        for h in helpers:
            h_name = str(h.get("lora") or "").strip()
            h_sm = float(h.get("strength_model", 0.24))
            h_sc = float(h.get("strength_clip", round(h_sm * 0.5, 2)))
            if h_name:
                short = Path(h_name).stem
                candidates.append((f"+ {short} @ {h_sm:.2f}", id_w, [{
                    "lora": h_name, "strength_model": h_sm, "strength_clip": h_sc, "enabled": True,
                    "role": "Stage 1 isolated helper",
                }]))
    elif stage == "stage2":
        id_w = float(body.get("identity_weight", 0.85))
        helpers = body.get("helpers") or []
        clean_helpers = [
            {
                "lora": str(h.get("lora")).strip(),
                "strength_model": float(h.get("strength_model", 0.24)),
                "strength_clip": float(h.get("strength_clip", 0.12)),
                "enabled": True,
                "role": "Stage 2 synergy helper",
            }
            for h in helpers if str(h.get("lora") or "").strip()
        ]
        candidates.append((f"Synergy ({len(clean_helpers)} helpers, ID @ {id_w:.2f})", id_w, clean_helpers))
    else:
        raise HTTPException(status_code=400, detail=f"Unknown calibration stage: {stage}")

    manifest_path = out_dir / "calibration_manifest.json"
    manifest: Dict[str, Any] = {}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    queued = 0
    try:
        for label, id_w, h_list in candidates:
            rec_obj = _build_calibration_recipe(base_recipe, identity_lora, id_w, h_list)
            rec_str = json.dumps(rec_obj)
            for idx_in_cand, sid in enumerate(slot_ids):
                p_graph = copy.deepcopy(base_graph)
                next_round = max_round_by_slot.get(sid, 0) + 1
                max_round_by_slot[sid] = next_round
                this_seed = fixed_seed + idx_in_cand

                tier = _slot_tier_name(sid)
                slot_in_tier = (sid - TIER_OFFSET[tier]) + 1
                fname = f"{tier}_S{slot_in_tier:02d}_R{next_round:02d}.png"
                manifest[fname] = {
                    "stage": stage,
                    "label": label,
                    "identity_lora": identity_lora,
                    "identity_weight": id_w,
                    "helpers": h_list,
                    "slot_id": sid,
                    "seed": this_seed,
                    "queued_at": time.time(),
                }

                for nid, ninfo in p_graph.items():
                    ctype = ninfo.get("class_type", "")
                    inputs = ninfo.get("inputs", {})
                    if "seed" in inputs and isinstance(inputs["seed"], int):
                        inputs["seed"] = this_seed
                    if "master_seed" in inputs and isinstance(inputs["master_seed"], int):
                        inputs["master_seed"] = this_seed
                    if ctype == "PrimitiveNode" and "value" in inputs and isinstance(inputs["value"], int):
                        inputs["value"] = this_seed
                    if ctype == "ZITHyperLoRALoader":
                        inputs["live_recipe_json"] = rec_str
                        inputs["master_identity_weight"] = round(id_w, 2)
                        inputs["weight_jitter_bracket"] = 0.0
                        inputs["tier_override"] = "Auto (From Tag)"
                        inputs["set_exploration_mode"] = "Bypass Sets (Use Raw Tier Recipe)"
                        if "anti_burn_limiter" in inputs:
                            inputs["anti_burn_limiter"] = anti_burn
                    elif ctype == "ZITMatrixSequencerNode":
                        inputs["sweep_mode"] = "🎲 Single Slot Direct Index"
                        inputs["direct_slot_index"] = sid
                        inputs["starting_round"] = next_round
                    elif ctype == "ZITPromptCaptionCompilerNode":
                        if "output_subfolder" in inputs:
                            inputs["output_subfolder"] = out_dir.name
                    elif ctype == "ZITBiometricCullingGateNode":
                        if "custom_output_dir" in inputs:
                            inputs["custom_output_dir"] = str(out_dir)

                req = urllib.request.Request(
                    f"{COMFY_URL}/prompt",
                    data=json.dumps({"prompt": p_graph, "client_id": "vespera_450_calibration"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with _LOCAL_OPENER.open(req, timeout=5.0) as resp:
                    resp.read()
                    queued += 1
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace") if hasattr(exc, "read") else str(exc)
        raise HTTPException(status_code=502, detail=f"ComfyUI rejected calibration prompt (HTTP {exc.code}): {err_body}")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to reach ComfyUI at {COMFY_URL}: {exc}")

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {
        "status": "queued",
        "stage": stage,
        "candidates": len(candidates),
        "queued": queued,
        "output_dir": str(out_dir),
        "message": f"Queued {queued} fixed-seed {stage.upper()} renders ({len(candidates)} candidate(s) × {len(slot_ids)} slots) into {out_dir.name}!",
    }


@app.get("/api/calibration/leaderboard")
def get_calibration_leaderboard(workspace_dir: str = Query(...)):
    """Aggregate live .meta.json scores grouped by calibration candidate."""
    out_dir = Path(workspace_dir.strip())
    if not out_dir.exists():
        return {"rows": [], "total_renders": 0, "expected_renders": 0}

    manifest_path = out_dir / "calibration_manifest.json"
    manifest: Dict[str, Any] = {}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    groups: Dict[str, Dict[str, Any]] = {}
    metas = sorted(out_dir.glob("*.meta.json"))
    for mf in metas:
        try:
            d = json.loads(mf.read_text(encoding="utf-8"))
        except Exception:
            continue
        fname = d.get("filename") or f"{mf.stem.replace('.meta', '')}.png"
        m_entry = manifest.get(fname)
        if m_entry:
            label = m_entry.get("label", "Unlabeled")
            stage = m_entry.get("stage", "custom")
        else:
            stack = d.get("active_lora_stack") or []
            label = " + ".join(f"{Path(x.get('name') or x.get('lora') or '').stem}@{x.get('strength_model')}" for x in stack) or "Unlabeled"
            stage = "untracked"

        g = groups.setdefault(label, {
            "label": label,
            "stage": stage,
            "count": 0,
            "passed": 0,
            "bios": [],
            "pores": [],
            "rgs": [],
            "files": [],
        })
        g["count"] += 1
        if str(d.get("culling_status", "")).startswith("PASS"):
            g["passed"] += 1
        bio = d.get("biometric_sim")
        if isinstance(bio, (int, float)) and bio >= 0:
            g["bios"].append(float(bio))
        pore = d.get("dermal_pore_score")
        if isinstance(pore, (int, float)):
            g["pores"].append(float(pore))
        rg = d.get("rg_color_ratio")
        if isinstance(rg, (int, float)):
            g["rgs"].append(float(rg))
        g["files"].append(fname)

    rows = []
    for g in groups.values():
        bios = g["bios"]
        pores = g["pores"]
        rgs = g["rgs"]
        rows.append({
            "label": g["label"],
            "stage": g["stage"],
            "count": g["count"],
            "passed": g["passed"],
            "pass_pct": round((g["passed"] / g["count"]) * 100.0, 1) if g["count"] else 0.0,
            "mean_bio": round(sum(bios) / len(bios), 4) if bios else None,
            "min_bio": round(min(bios), 4) if bios else None,
            "max_bio": round(max(bios), 4) if bios else None,
            "mean_pore": round(sum(pores) / len(pores), 1) if pores else None,
            "mean_rg": round(sum(rgs) / len(rgs), 2) if rgs else None,
            "files": g["files"],
        })

    rows.sort(key=lambda r: (r["mean_bio"] if r["mean_bio"] is not None else -1.0, r["pass_pct"]), reverse=True)
    return {"rows": rows, "total_renders": len(metas), "expected_renders": len(manifest)}


@app.post("/api/calibration/promote")
def promote_calibration_winner(body: dict = Body(...)):
    """Backup dataset_450_recipes.json, then promote the winning Calibration stack globally."""
    identity_lora = str(body.get("identity_lora") or "").strip()
    identity_weight = round(float(body.get("identity_weight", 0.85)), 2)
    helpers = body.get("helpers") or []
    if not identity_lora:
        raise HTTPException(status_code=400, detail="identity_lora is required.")

    backup_dir = DATA_DIR / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")
    if DATASET_RECIPE_PATH.exists():
        shutil.copy2(DATASET_RECIPE_PATH, backup_dir / f"dataset_450_recipes_pre_promote_{ts}.json")

    rec = load_dataset_recipes()
    rec["master_identity"] = {
        "lora": identity_lora,
        "default_strength_model": identity_weight,
        "default_strength_clip": identity_weight,
        "enabled": True,
        "role": "Promoted via 450 Studio Calibration Lab",
    }
    clean_helpers = [
        {
            "lora": str(h.get("lora")).strip(),
            "strength_model": round(float(h.get("strength_model", 0.24)), 2),
            "strength_clip": round(float(h.get("strength_clip", 0.12)), 2),
            "enabled": True,
            "role": "Promoted via 450 Studio Calibration Lab",
        }
        for h in helpers if str(h.get("lora") or "").strip()
    ]
    _sync_global_stack_across_tiers(rec, clean_helpers)
    for tv in rec.get("tiers", {}).values():
        if "loras" in tv:
            tv["loras"] = copy.deepcopy(clean_helpers)
    save_dataset_recipes(rec)

    compact_rec = json.dumps(rec, ensure_ascii=False)
    for tpl_path in (API_PROMPT_TEMPLATE_PATH, API_PROMPT_TEMPLATE_FACEDETAILER_PATH):
        if tpl_path.exists():
            tpl = json.loads(tpl_path.read_text(encoding="utf-8"))
            for node in tpl.values():
                if isinstance(node, dict) and node.get("class_type") == "ZITHyperLoRALoader":
                    inp = node.setdefault("inputs", {})
                    inp["master_identity_weight"] = identity_weight
                    inp["live_recipe_json"] = compact_rec
            tpl_path.write_text(json.dumps(tpl, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "status": "promoted",
        "message": f"Promoted {identity_lora} @ {identity_weight} + {len(clean_helpers)} helper(s) to Global Stack & API templates!",
        "recipe": rec,
    }


TELEMETRY_LOG_PATH = DATA_DIR / "ui_usage_telemetry.jsonl"
FACE_REFS_DIR = COMFY_OUTPUT_ROOT / "Face_references"
BODY_REFS_DIR = BASE_DIR / "Golden_Vault_Archive" / "T2"


@app.post("/api/telemetry/event")
def log_ui_telemetry(body: dict = Body(...)):
    """Lightweight non-blocking UI usage telemetry logger for UX evolution audits."""
    entry = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "action": str(body.get("action") or "click")[:40],
        "id": str(body.get("id") or "")[:80],
        "label": str(body.get("label") or "")[:120],
        "tag": str(body.get("tag") or "")[:24],
    }
    try:
        TELEMETRY_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(TELEMETRY_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass
    return {"status": "ok"}


@app.get("/api/telemetry/summary")
def get_ui_telemetry_summary():
    """Aggregate click/usage counts from ui_usage_telemetry.jsonl for curation_steward."""
    if not TELEMETRY_LOG_PATH.exists():
        return {"total_events": 0, "top_controls": []}
    counts: Dict[str, Dict[str, Any]] = {}
    total = 0
    for line in TELEMETRY_LOG_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue
        total += 1
        key = ev.get("id") or ev.get("label") or ev.get("action") or "unknown"
        bucket = counts.setdefault(key, {"key": key, "label": ev.get("label", ""), "action": ev.get("action", ""), "count": 0})
        bucket["count"] += 1
    ranked = sorted(counts.values(), key=lambda x: x["count"], reverse=True)
    return {"total_events": total, "top_controls": ranked[:40]}


@app.get("/api/reference_anchors")
def list_reference_anchors():
    """List Golden Face & Body/Angle Reference PNGs for the upgraded Ref Drawer."""
    face_files = sorted([p.name for p in FACE_REFS_DIR.glob("*.png")]) if FACE_REFS_DIR.exists() else []
    body_files = sorted([p.name for p in BODY_REFS_DIR.glob("*.png")]) if BODY_REFS_DIR.exists() else []
    return {"face": face_files, "body": body_files}


@app.get("/api/reference_image")
def serve_reference_image(group: str = Query(...), fname: str = Query(...)):
    """Serve a single PNG from Face_references or reference_anchors safely."""
    base = FACE_REFS_DIR if group == "face" else (BODY_REFS_DIR if group == "body" else None)
    if base is None:
        raise HTTPException(status_code=400, detail="Invalid reference group.")
    target = (base / Path(fname).name).resolve()
    if not str(target).startswith(str(base.resolve())) or not target.exists():
        raise HTTPException(status_code=404, detail="Reference image not found.")
    return FileResponse(target)


_QA_LOCK = threading.Lock()
_QA_JOB: Dict[str, Any] = {
    "running": False,
    "status": "idle",
    "workspace_dir": "",
    "scanned": 0,
    "total": 0,
    "kept": 0,
    "quarantined": 0,
    "vision_checked": 0,
    "recommendations": [],
    "quarantined_files": [],
    "cancel": False,
}


def _quarantine_render(ws_path: Path, fname: str) -> None:
    """Move rejected PNG, .meta.json, and crop PNG into _rejected_mutations/ (never delete)."""
    rej_dir = ws_path / "_rejected_mutations"
    rej_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(fname).stem
    for src in (ws_path / fname, ws_path / f"{stem}.meta.json", ws_path / "crops" / f"crop_{stem}.png"):
        if src.exists():
            shutil.move(str(src), str(rej_dir / src.name))


def _vision_check_render(img_path: Path, model_name: str, framing: str) -> Dict[str, Any]:
    """Ask local Ollama Vision (qwen2.5vl) for binary mutation/corner-leg/ghost-hosiery check."""
    import base64
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    prompt = (
        f"Inspect this AI portrait ({framing} framing) strictly for defects. Reply ONLY in JSON with boolean keys: "
        '{"corner_legs_or_extra_people": false, "limb_or_hand_mutation": false, "ghost_hosiery_on_bare_legs": false, "severe_hair_or_face_drift": false, "note": "short reason"}. '
        "Mark true ONLY for clear defects (disembodied feet/shoes/people in corners, extra/melted fingers or limbs, unprompted sheer tights, or wrong face/short bob)."
    )
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt, "images": [b64]}],
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.1},
    }
    req = urllib.request.Request(
        f"{recipe_core.OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with _LOCAL_OPENER.open(req, timeout=25.0) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    content = (raw.get("message") or {}).get("content") or "{}"
    return json.loads(content)


def _run_visual_qa_worker(ws: str, auto_quarantine: bool = True, run_vision: bool = True) -> None:
    ws_path = Path(ws)
    metas = sorted(ws_path.glob("*.meta.json"))
    vision_model = recipe_core.get_available_vision_model() if run_vision else ""

    tier_stats: Dict[str, Dict[str, Any]] = {}
    with _QA_LOCK:
        _QA_JOB.update({
            "running": True,
            "status": "running",
            "workspace_dir": ws,
            "scanned": 0,
            "total": len(metas),
            "kept": 0,
            "quarantined": 0,
            "vision_checked": 0,
            "recommendations": [],
            "quarantined_files": [],
            "cancel": False,
        })

    for mp in metas:
        with _QA_LOCK:
            if _QA_JOB["cancel"]:
                _QA_JOB["status"] = "cancelled"
                _QA_JOB["running"] = False
                return
        try:
            d = json.loads(mp.read_text(encoding="utf-8"))
        except Exception:
            continue

        fname = d.get("filename") or f"{mp.stem.replace('.meta', '')}.png"
        tier = str(d.get("tier") or "T1")
        ts = tier_stats.setdefault(tier, {"total": 0, "kept": 0, "bio_fail": 0, "rg_fail": 0, "vis_fail": 0})
        ts["total"] += 1

        cull = str(d.get("culling_status") or "")
        is_gate_pass = cull.startswith("PASS")
        if not is_gate_pass:
            if "BIOMETRIC" in cull:
                ts["bio_fail"] += 1
            elif "BRONZER" in cull:
                ts["rg_fail"] += 1
            if auto_quarantine:
                _quarantine_render(ws_path, fname)
            with _QA_LOCK:
                _QA_JOB["scanned"] += 1
                _QA_JOB["quarantined"] += 1
                _QA_JOB["quarantined_files"].append(f"{fname} ({cull})")
            continue

        # Already vision-checked cleanly in a prior pass?
        if d.get("qa_inspected") and d.get("qa_verdict") == "PASS":
            ts["kept"] += 1
            with _QA_LOCK:
                _QA_JOB["scanned"] += 1
                _QA_JOB["kept"] += 1
            continue

        vis_fail_reason = ""
        img_path = ws_path / fname
        if run_vision and vision_model and img_path.exists():
            try:
                verdict = _vision_check_render(img_path, vision_model, str(d.get("framing") or ""))
                with _QA_LOCK:
                    _QA_JOB["vision_checked"] += 1
                bad_keys = [
                    k for k in ("corner_legs_or_extra_people", "limb_or_hand_mutation", "ghost_hosiery_on_bare_legs", "severe_hair_or_face_drift")
                    if verdict.get(k) is True
                ]
                if bad_keys:
                    vis_fail_reason = f"{','.join(bad_keys)}: {verdict.get('note', '')}"
            except Exception:
                pass

        if vis_fail_reason:
            ts["vis_fail"] += 1
            if auto_quarantine:
                _quarantine_render(ws_path, fname)
            with _QA_LOCK:
                _QA_JOB["scanned"] += 1
                _QA_JOB["quarantined"] += 1
                _QA_JOB["quarantined_files"].append(f"{fname} ({vis_fail_reason})")
        else:
            ts["kept"] += 1
            d["qa_inspected"] = True
            d["qa_verdict"] = "PASS"
            mp.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
            with _QA_LOCK:
                _QA_JOB["scanned"] += 1
                _QA_JOB["kept"] += 1

    recs: List[str] = []
    for t in ("T1", "T2", "T3", "T4", "T5"):
        st = tier_stats.get(t)
        if not st:
            recs.append(f"{t}: 0 renders yet — queue {t} deficit slots next.")
            continue
        pct = round((st["kept"] / st["total"]) * 100.0, 1) if st["total"] else 0.0
        if pct < 45.0:
            recs.append(f"{t} pass rate is {pct}% ({st['kept']}/{st['total']}) — {st['bio_fail']} BioDrift, {st['vis_fail']} visual defects; prioritize {t} rerenders.")
    if not recs:
        recs.append("All active tiers passing cleanly — ready to queue remaining 450 deficits!")

    with _QA_LOCK:
        _QA_JOB["recommendations"] = recs
        _QA_JOB["status"] = "done"
        _QA_JOB["running"] = False


@app.post("/api/qa/run")
def start_visual_qa(body: dict = Body(default={})):
    """Launch background Auto-QA Inspector on workspace_dir."""
    cfg = load_config()
    ws = str(body.get("workspace_dir") or cfg["workspace_dir"]).strip()
    auto_q = bool(body.get("auto_quarantine", True))
    run_vis = bool(body.get("run_vision", True))
    with _QA_LOCK:
        if _QA_JOB["running"]:
            return {"status": "already_running", "job": _QA_JOB}
    t = threading.Thread(target=_run_visual_qa_worker, args=(ws, auto_q, run_vis), daemon=True)
    t.start()
    return {"status": "started", "workspace_dir": ws}


@app.get("/api/qa/status")
def get_visual_qa_status():
    with _QA_LOCK:
        return {k: v for k, v in _QA_JOB.items()}


@app.post("/api/qa/cancel")
def cancel_visual_qa():
    with _QA_LOCK:
        if _QA_JOB["running"]:
            _QA_JOB["cancel"] = True
            return {"status": "cancelling"}
    return {"status": "idle"}


@app.get("/api/hud")
def get_hud():
    """Live telemetry for ComfyUI queue & RTX 4070 VRAM."""
    comfy_info = {"running": 0, "pending": 0, "online": False}
    try:
        req = urllib.request.Request(f"{COMFY_URL}/queue")
        with _LOCAL_OPENER.open(req, timeout=0.6) as resp:
            if resp.status == 200:
                qdata = json.loads(resp.read().decode("utf-8"))
                comfy_info["online"] = True
                comfy_info["running"] = len(qdata.get("queue_running", []))
                comfy_info["pending"] = len(qdata.get("queue_pending", []))
    except Exception:
        pass

    now = time.time()
    if now - _HUD_CACHE["vram_time"] >= 10.0:
        vram_info = dict(_HUD_CACHE["vram_info"])
        try:
            out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
                timeout=1.5,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            parts = out.strip().splitlines()[0].split(",")
            if len(parts) == 2:
                used, total = int(parts[0].strip()), int(parts[1].strip())
                vram_info = {"used_mb": used, "total_mb": total, "pct": round(used / max(1, total) * 100.0, 1)}
        except Exception:
            pass
        _HUD_CACHE["vram_info"] = vram_info
        _HUD_CACHE["vram_time"] = now

    return {"comfy": comfy_info, "vram": _HUD_CACHE["vram_info"]}


@app.get("/api/master_reference")
def serve_master_reference():
    if not TURNAROUND_REF_PATH.exists():
        raise HTTPException(status_code=404, detail="Reference turnaround image not found")
    return FileResponse(TURNAROUND_REF_PATH)


def _ensure_face_crop(ws_path: Path, parent_name: str, crop_path: Path) -> Optional[Path]:
    """Generate a 512x512 upper-center face crop on demand if missing."""
    src = ws_path / parent_name
    if not src.exists():
        return None
    try:
        crop_path.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src) as img:
            w, h = img.size
            crop_size = min(512, w, h)
            cx = w // 2
            cy = int(h * 0.34)
            half = crop_size // 2
            x0 = max(0, min(w - crop_size, cx - half))
            y0 = max(0, min(h - crop_size, cy - half))
            cropped = img.crop((x0, y0, x0 + crop_size, y0 + crop_size))
            cropped.save(crop_path)
            return crop_path
    except Exception:
        return src


@app.get("/images/{fname}")
def serve_image(fname: str, workspace_dir: Optional[str] = Query(None)):
    cfg = load_config()
    ws_path = Path((workspace_dir or cfg["workspace_dir"]).strip())
    safe_name = Path(fname).name

    direct = ws_path / safe_name
    if direct.exists() and direct.is_file():
        return FileResponse(direct)

    crop_p = ws_path / "crops" / safe_name
    if crop_p.exists() and crop_p.is_file():
        return FileResponse(crop_p)

    if safe_name.startswith("crop_"):
        parent_name = safe_name[5:]
        generated = _ensure_face_crop(ws_path, parent_name, crop_p)
        if generated and generated.exists():
            return FileResponse(generated)

    raise HTTPException(status_code=404, detail="Image not found")


@app.get("/", response_class=HTMLResponse)
def index():
    if not HTML_PATH.exists():
        raise HTTPException(status_code=500, detail="dataset_450_studio.html not found")
    return HTMLResponse(content=HTML_PATH.read_text(encoding="utf-8"))


def main() -> None:
    uvicorn.run(app, host="127.0.0.1", port=8886)


if __name__ == "__main__":
    main()
