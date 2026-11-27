"""
👑 Vespera ZIT v2.0 Curation Studio WebUI (Dynamic Tier-by-Tier Architecture)
FastAPI Backend supporting:
- Dynamic batch rendering (no static placeholders)
- Live 2-second auto-polling
- Golden Vault selective flushing & rejected render purging
- Multimodal Vision AI Evaluation (qwen2.5-vl-7b-instruct-q4_k_m.gguf / qwen2.5vl:3b standby)
- Flexible batch queuing in ComfyUI
"""

import os
import re
import sys
import json
import shutil
import sqlite3
import copy
import base64
import time
import subprocess
import urllib.request
import urllib.error
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

from fastapi import FastAPI, HTTPException, Body, Query
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vision_synthesis  # noqa: E402
from vision_synthesis import synth_log  # noqa: E402

app = FastAPI(title="Vespera ZIT Dynamic Curation Studio (v2.0)")

BASE_DIR = Path(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation")
WORKSPACE_DIR = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")
CROPS_DIR = WORKSPACE_DIR / "crops"
GOLDEN_ANCHOR_DIR = WORKSPACE_DIR / "Golden_Vault_Archive"
DATASET_EXPORT_DIR = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1")
RECIPE_PATH = BASE_DIR / "data" / "tier_lora_recipes_phase1.json"
DATASET_450_RECIPE_PATH = BASE_DIR / "data" / "dataset_450_recipes.json"
COMFY_NODE_RECIPE_PATH = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data\tier_lora_recipes_phase1.json")
DB_PATH = BASE_DIR / "data" / "curation_manifest.db"
DOSSIER_PATH = BASE_DIR / "data" / "latest_synthesis_dossier.json"
EVOLVED_CHAR_PATH = BASE_DIR / "data" / "characters" / "vespera_evolved.json"
BASE_CHAR_PATH = BASE_DIR / "data" / "characters" / "vespera.json"
COMFY_URL = "http://127.0.0.1:8188"
COMFY_LORAS_DIR = Path(r"D:\AI\Projects\ComfyUI\models\loras")
OLLAMA_URL = "http://127.0.0.1:11434"
HTML_PATH = Path(__file__).parent / "curation_studio.html"

# Preferred vision model (qwen2.5-vl-7b-instruct-q4_k_m.gguf, with qwen2.5vl:3b fallback while downloading)
PREFERRED_VISION_MODEL = os.environ.get("VESPERA_VISION_MODEL", "qwen2.5-vl-7b-instruct-q4_k_m")
FALLBACK_VISION_MODEL = "qwen2.5vl:3b"

# Ensure directories exist
WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
CROPS_DIR.mkdir(parents=True, exist_ok=True)
GOLDEN_ANCHOR_DIR.mkdir(parents=True, exist_ok=True)
DATASET_EXPORT_DIR.mkdir(parents=True, exist_ok=True)
for t in ["T1", "T2", "T3", "T4", "T5"]:
    (GOLDEN_ANCHOR_DIR / t).mkdir(parents=True, exist_ok=True)
    (GOLDEN_ANCHOR_DIR / t / "crops").mkdir(parents=True, exist_ok=True)
    (DATASET_EXPORT_DIR / t).mkdir(parents=True, exist_ok=True)


_SYNTH_STATE = {"running": False, "stage": "Idle", "updated_at": 0.0}


def set_synth_stage(stage: str):
    global _SYNTH_STATE
    _SYNTH_STATE["running"] = (stage != "Idle")
    _SYNTH_STATE["stage"] = stage
    _SYNTH_STATE["updated_at"] = time.time()
    synth_log(f"STAGE: {stage}")


def get_db() -> sqlite3.Connection:
    """Central SQLite connection manager with WAL mode and 5000ms busy timeout."""
    conn = sqlite3.connect(DB_PATH, timeout=5.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS slot_locks (
            slot_id INTEGER,
            tier TEXT,
            filename TEXT PRIMARY KEY,
            crop_filename TEXT,
            dermal_pore_score REAL,
            rg_color_ratio REAL,
            culling_status TEXT,
            training_caption TEXT,
            active_lora_stack TEXT,
            set_id TEXT,
            set_name TEXT,
            is_locked INTEGER DEFAULT 0,
            is_archived INTEGER DEFAULT 0,
            notes TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("PRAGMA table_info(slot_locks)")
    cols = [r[1] for r in cur.fetchall()]
    expected_cols = {
        "set_id": "TEXT",
        "set_name": "TEXT",
        "active_lora_stack": "TEXT",
        "notes": "TEXT",
        "is_locked": "INTEGER DEFAULT 0",
        "is_archived": "INTEGER DEFAULT 0",
        "composite_parity_score": "REAL DEFAULT 0.0",
        "rpg_tier": "TEXT DEFAULT 'B'",
        "is_skipped": "INTEGER DEFAULT 0",
        "director_note": "TEXT DEFAULT ''"
    }
    for col, col_type in expected_cols.items():
        if col not in cols:
            cur.execute(f"ALTER TABLE slot_locks ADD COLUMN {col} {col_type}")

    # Golden Vault champions archive table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS golden_champions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slot_id INTEGER,
            tier TEXT,
            filename TEXT UNIQUE,
            crop_filename TEXT,
            dermal_pore_score REAL,
            rg_color_ratio REAL,
            culling_status TEXT,
            training_caption TEXT,
            active_lora_stack TEXT,
            set_id TEXT,
            set_name TEXT,
            vault_path TEXT,
            composite_parity_score REAL DEFAULT 0.0,
            rpg_tier TEXT DEFAULT 'B',
            flushed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("PRAGMA table_info(golden_champions)")
    gc_cols = [r[1] for r in cur.fetchall()]
    if "composite_parity_score" not in gc_cols:
        cur.execute("ALTER TABLE golden_champions ADD COLUMN composite_parity_score REAL DEFAULT 0.0")
    if "rpg_tier" not in gc_cols:
        cur.execute("ALTER TABLE golden_champions ADD COLUMN rpg_tier TEXT DEFAULT 'B'")
    if "director_note" not in gc_cols:
        cur.execute("ALTER TABLE golden_champions ADD COLUMN director_note TEXT DEFAULT ''")

    # Backfill initial composite_parity_score for existing champions if 0.0
    cur.execute("SELECT id, dermal_pore_score, rg_color_ratio FROM golden_champions WHERE composite_parity_score IS NULL OR composite_parity_score = 0.0")
    to_backfill = cur.fetchall()
    for gc_id, pore_s, rg_r in to_backfill:
        p_val = pore_s or 520.0
        r_val = rg_r or 1.35
        p_norm = max(0.0, min(1.0, (p_val - 200.0) / 450.0))
        rg_diff = abs(r_val - 1.35)
        rg_norm = max(0.0, min(1.0, 1.0 - (rg_diff / 0.35)))
        cv_s = (p_norm * 0.6) + (rg_norm * 0.4)
        backfill_score = round(0.55 + (cv_s * 0.25), 3) # nominal 0.70 - 0.80
        cur.execute("UPDATE golden_champions SET composite_parity_score = ? WHERE id = ?", (backfill_score, gc_id))

    conn.commit()
    conn.close()

init_db()


_TIER_RE = re.compile(r"T(?:ier)?[\s_\-]*([1-5])", re.I)

def norm_tier(raw) -> str:
    """'T5', 'T5_03_R1_x', 'Tier 3: Couture', '4' -> 'T1'..'T5'. Unknown -> 'T1'."""
    s = str(raw or "")
    m = _TIER_RE.search(s) or re.search(r"([1-5])", s)
    return f"T{m.group(1)}" if m else "T1"


def calculate_composite_parity_score(
    vision_scores: dict,
    pore_score: float,
    rg_ratio: float,
    director_compliance: float = 85.0
) -> float:
    """Computes a normalized composite parity score [0.0, 1.0] from Vision LLM + OpenCV metrics."""
    sem_weights = {
        "eye_geometry": 0.20,
        "dermal_pore_acutance": 0.15,
        "lip_and_expression": 0.20,
        "bone_structure": 0.20,
        "hair_fidelity": 0.15,
        "skin_undertones": 0.10
    }
    sem_total = 0.0
    for dim, w in sem_weights.items():
        val = float(vision_scores.get(dim, 78.0)) if vision_scores else 78.0
        sem_total += (val / 100.0) * w

    semantic_score = (sem_total * 0.75) + ((director_compliance / 100.0) * 0.25)

    pore_val = float(pore_score) if pore_score else 520.0
    rg_val = float(rg_ratio) if rg_ratio else 1.35

    pore_norm = max(0.0, min(1.0, (pore_val - 200.0) / 450.0))
    rg_diff = abs(rg_val - 1.35)
    rg_norm = max(0.0, min(1.0, 1.0 - (rg_diff / 0.35)))
    cv_score = (pore_norm * 0.60) + (rg_norm * 0.40)

    composite = (semantic_score * 0.65) + (cv_score * 0.35)
    return round(float(max(0.0, min(1.0, composite))), 3)


_HUD_TELEMETRY_CACHE = {
    "vram_time": 0.0,
    "vram_info": {"used_mb": 0, "total_mb": 12288, "pct": 0},
    "ollama_time": 0.0,
    "ollama_info": {"online": False, "vision_model": FALLBACK_VISION_MODEL},
}

_RENDERS_CACHE: Dict[str, Any] = {
    "time": 0.0,
    "tier": None,
    "payload": None,
}


def get_available_vision_model() -> str:
    """Checks Ollama for the vision model (cached 5s) to eliminate blocking HTTP timeouts."""
    now = time.time()
    if now - _HUD_TELEMETRY_CACHE["ollama_time"] < 5.0:
        return _HUD_TELEMETRY_CACHE["ollama_info"].get("vision_model", FALLBACK_VISION_MODEL)

    ollama_online = False
    vision_model = FALLBACK_VISION_MODEL
    try:
        req = urllib.request.Request(f"{OLLAMA_URL}/api/tags")
        with urllib.request.urlopen(req, timeout=0.5) as resp:
            if resp.status == 200:
                ollama_online = True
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
    _HUD_TELEMETRY_CACHE["ollama_info"] = {"online": ollama_online, "vision_model": vision_model}
    _HUD_TELEMETRY_CACHE["ollama_time"] = now
    return vision_model


@app.get("/api/renders")
def get_renders(tier: Optional[str] = Query(None)):
    """Dynamic render feed for the active workspace, filtered by tier (fast cached)."""
    t_filter = (tier or "ALL").upper()
    now = time.time()
    if _RENDERS_CACHE.get("payload") and _RENDERS_CACHE.get("tier") == t_filter and (now - _RENDERS_CACHE.get("time", 0.0) < 1.5):
        return _RENDERS_CACHE["payload"]

    meta_files = sorted(list(WORKSPACE_DIR.glob("*.meta.json")), key=lambda p: p.stat().st_mtime, reverse=True)
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT filename, is_locked, composite_parity_score, rpg_tier, is_skipped, director_note FROM slot_locks")
    locks_map = {row[0]: {"is_locked": bool(row[1]), "parity_score": float(row[2] or 0.0), "rpg_tier": row[3] or "", "is_skipped": bool(row[4]), "director_note": row[5] or ""} for row in cur.fetchall()}
    conn.close()

    latest_dossier = {}
    if DOSSIER_PATH.exists():
        try:
            latest_dossier = json.loads(DOSSIER_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    v_scores = latest_dossier.get("biometric_scores", {})
    comp_score = float(latest_dossier.get("director_compliance_score", 85.0))

    renders = []
    tier_counts = {"T1": 0, "T2": 0, "T3": 0, "T4": 0, "T5": 0}
    locked_count = 0

    for mf in meta_files:
        try:
            with open(mf, "r", encoding="utf-8") as f:
                data = json.load(f)
            fname = data.get("filename", "")
            if not fname:
                continue
            
            raw_tier = data.get("tier", "T1")
            t_key = norm_tier(raw_tier)
            tier_counts[t_key] = tier_counts.get(t_key, 0) + 1
            
            lk_info = locks_map.get(fname, {})
            is_locked = lk_info.get("is_locked", False)
            if is_locked:
                locked_count += 1

            saved_p = lk_info.get("parity_score", 0.0)
            if saved_p > 0.0:
                p_score = saved_p
            else:
                p_score = calculate_composite_parity_score(
                    v_scores,
                    data.get("dermal_pore_score", 0.0),
                    data.get("rg_color_ratio", 1.0),
                    comp_score
                )

            if tier and tier.upper() != "ALL" and t_key != tier.upper():
                continue

            # Parse round and slot_in_tier from data or filename
            slot_in_tier = data.get("slot_in_tier")
            round_num = data.get("round_number")
            if slot_in_tier is None or round_num is None:
                m_sr = re.search(r"T\d+_S(\d+)_R(\d+)", fname)
                if m_sr:
                    slot_in_tier = int(m_sr.group(1))
                    round_num = int(m_sr.group(2))
                else:
                    slot_in_tier = int(data.get("slot_id", 0)) + 1
                    round_num = 1

            renders.append({
                "filename": fname,
                "crop_filename": data.get("crop_filename", f"crop_{fname}"),
                "slot_id": data.get("slot_id", 0),
                "slot_in_tier": slot_in_tier,
                "round_number": round_num,
                "tier": t_key,
                "set_id": data.get("set_id", "default"),
                "set_name": data.get("set_name", "Primary Recipe"),
                "seed": data.get("seed", 0),
                "framing": data.get("framing", "medium"),
                "pose": data.get("pose", ""),
                "expression": data.get("expression", ""),
                "is_bare_face": data.get("is_bare_face", True),
                "dermal_pore_score": data.get("dermal_pore_score", 0.0),
                "rg_color_ratio": data.get("rg_color_ratio", 1.0),
                "parity_score": p_score,
                "culling_status": data.get("culling_status", "PASS"),
                "training_caption": data.get("training_caption", ""),
                "wardrobe": data.get("wardrobe", ""),
                "scene": data.get("scene", ""),
                "pose_name": data.get("pose_name", ""),
                "pose_index": data.get("pose_index"),
                "archetype_block": data.get("archetype_block"),
                "active_lora_stack": data.get("active_lora_stack", []),
                "is_locked": is_locked,
                "is_skipped": lk_info.get("is_skipped", False),
                "rpg_tier": data.get("rpg_tier") or lk_info.get("rpg_tier") or "",
                "director_note": data.get("director_note") or lk_info.get("director_note") or ""
            })
        except Exception:
            pass

    active_tier = tier.upper() if (tier and tier.upper() != "ALL") else "T1"
    if not tier or tier.upper() == "ALL":
        for t, c in tier_counts.items():
            if c > 0:
                active_tier = t
                break

    skipped_count = sum(1 for r in renders if r["is_skipped"])
    res = {
        "active_tier": active_tier,
        "total_workspace_renders": len(meta_files),
        "tier_counts": tier_counts,
        "locked_count": locked_count,
        "skipped_count": skipped_count,
        "renders": renders,
        "active_vision_model": get_available_vision_model()
    }
    _RENDERS_CACHE["time"] = now
    _RENDERS_CACHE["tier"] = t_filter
    _RENDERS_CACHE["payload"] = res
    return res


@app.get("/api/slots")
def get_slots():
    """Backward compatibility wrapper: returns renders payload."""
    return get_renders(tier="ALL").get("renders", [])


@app.post("/api/rate_render")
def rate_render(body: dict = Body(...)):
    """Sets the RPG Tier bracket (S, A, B, C, F) for a candidate render."""
    _RENDERS_CACHE["time"] = 0.0
    filename = body.get("filename", "")
    raw_tier = str(body.get("rpg_tier") or body.get("tier", "")).upper().strip()
    rpg_tier = raw_tier if raw_tier in ["S", "A", "B", "C", "F"] else ""

    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename parameter")

    stem = Path(filename).stem
    meta_path = WORKSPACE_DIR / f"{stem}.meta.json"
    m_data = {}
    if meta_path.exists():
        try:
            m_data = json.loads(meta_path.read_text(encoding="utf-8"))
            m_data["rpg_tier"] = rpg_tier
            meta_path.write_text(json.dumps(m_data, indent=2), encoding="utf-8")
        except Exception:
            pass

    # Auto-lock ONLY S-Tier champions; auto-unlock C/F defect candidates; A/B remain manual-lock only
    auto_lock_val = 1 if rpg_tier == "S" else 0 if rpg_tier in ("C", "F") else None

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT filename, is_locked FROM slot_locks WHERE filename = ?", (filename,))
    exists = cur.fetchone()
    if exists:
        if auto_lock_val is not None:
            cur.execute("UPDATE slot_locks SET rpg_tier = ?, is_locked = ? WHERE filename = ?", (rpg_tier, auto_lock_val, filename))
        else:
            cur.execute("UPDATE slot_locks SET rpg_tier = ? WHERE filename = ?", (rpg_tier, filename))
    else:
        slot_id = int(m_data.get("slot_id", 0))
        raw_t = m_data.get("tier", "T1")
        t_key = norm_tier(raw_t)
        cur.execute("""
            INSERT OR REPLACE INTO slot_locks 
            (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status, training_caption, active_lora_stack, set_id, set_name, is_locked, is_archived, composite_parity_score, rpg_tier)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0.0, ?)
        """, (
            slot_id,
            t_key,
            filename,
            m_data.get("crop_filename", f"crop_{filename}"),
            m_data.get("dermal_pore_score", 0.0),
            m_data.get("rg_color_ratio", 1.0),
            m_data.get("culling_status", "PASS"),
            m_data.get("training_caption", ""),
            json.dumps(m_data.get("active_lora_stack", [])),
            m_data.get("set_id", "default"),
            m_data.get("set_name", "Primary Recipe"),
            1 if auto_lock_val == 1 else 0,
            rpg_tier
        ))
    conn.commit()
    conn.close()
    return {"status": "success", "filename": filename, "rpg_tier": rpg_tier}


@app.post("/api/save_note")
def save_director_note(body: dict = Body(...)):
    """Saves a director critique note for a candidate render."""
    _RENDERS_CACHE["time"] = 0.0
    filename = body.get("filename", "").strip()
    director_note = body.get("director_note", "").strip()

    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename parameter")

    stem = Path(filename).stem
    meta_path = WORKSPACE_DIR / f"{stem}.meta.json"
    m_data = {}
    if meta_path.exists():
        try:
            m_data = json.loads(meta_path.read_text(encoding="utf-8"))
            m_data["director_note"] = director_note
            meta_path.write_text(json.dumps(m_data, indent=2), encoding="utf-8")
        except Exception:
            pass

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT filename FROM slot_locks WHERE filename = ?", (filename,))
    exists = cur.fetchone()
    if exists:
        cur.execute("UPDATE slot_locks SET director_note = ? WHERE filename = ?", (director_note, filename))
    else:
        slot_id = int(m_data.get("slot_id", 0))
        raw_t = m_data.get("tier", "T1")
        t_key = norm_tier(raw_t)
        cur.execute("""
            INSERT OR REPLACE INTO slot_locks 
            (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status, training_caption, active_lora_stack, set_id, set_name, is_locked, is_archived, composite_parity_score, rpg_tier, director_note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, 0.0, ?, ?)
        """, (
            slot_id,
            t_key,
            filename,
            m_data.get("crop_filename", f"crop_{filename}"),
            m_data.get("dermal_pore_score", 0.0),
            m_data.get("rg_color_ratio", 1.0),
            m_data.get("culling_status", "PASS"),
            m_data.get("training_caption", ""),
            json.dumps(m_data.get("active_lora_stack", [])),
            m_data.get("set_id", "default"),
            m_data.get("set_name", "Primary Recipe"),
            m_data.get("rpg_tier", ""),
            director_note
        ))
    conn.commit()
    conn.close()
    return {"status": "success", "filename": filename, "director_note": director_note}


@app.post("/api/lock_render")
@app.post("/api/lock_slot")
def lock_render(body: dict = Body(...)):
    """Toggles lock state for a candidate render."""
    _RENDERS_CACHE["time"] = 0.0
    filename = body.get("filename", "")
    slot_id = int(body.get("slot_id", 0))

    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename parameter")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT filename, is_locked, rpg_tier, is_skipped FROM slot_locks WHERE filename = ?", (filename,))
    existing = cur.fetchone()
    if existing and existing[3] == 1:
        cur.execute("UPDATE slot_locks SET is_skipped = 0 WHERE filename = ?", (filename,))

    # Toggle off if already locked
    if existing and existing[1] == 1:
        cur.execute("UPDATE slot_locks SET is_locked = 0 WHERE filename = ?", (filename,))
        conn.commit()
        conn.close()
        return {"status": "unlocked", "filename": filename, "slot_id": slot_id, "state": "REJECTED"}

    meta_path = WORKSPACE_DIR / f"{Path(filename).stem}.meta.json"
    if not meta_path.exists():
        conn.close()
        raise HTTPException(status_code=404, detail="Metadata for render not found on disk")

    with open(meta_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    raw_tier = data.get("tier", "T1")
    t_key = norm_tier(raw_tier)
    rpg_t = existing[2] if (existing and existing[2]) else data.get("rpg_tier", "B")

    latest_dossier = {}
    if DOSSIER_PATH.exists():
        try:
            latest_dossier = json.loads(DOSSIER_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    v_scores = latest_dossier.get("biometric_scores", {})
    comp_score = float(latest_dossier.get("director_compliance_score", 85.0))
    p_score = calculate_composite_parity_score(
        v_scores,
        data.get("dermal_pore_score", 0.0),
        data.get("rg_color_ratio", 1.0),
        comp_score
    )

    cur.execute("""
        INSERT OR REPLACE INTO slot_locks 
        (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status, training_caption, active_lora_stack, set_id, set_name, is_locked, is_archived, composite_parity_score, rpg_tier)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 0, ?, ?)
    """, (
        slot_id,
        t_key,
        filename,
        data.get("crop_filename", f"crop_{filename}"),
        data.get("dermal_pore_score", 0.0),
        data.get("rg_color_ratio", 1.0),
        data.get("culling_status", "PASS"),
        data.get("training_caption", ""),
        json.dumps(data.get("active_lora_stack", [])),
        data.get("set_id", "default"),
        data.get("set_name", "Primary Recipe"),
        p_score,
        rpg_t
    ))
    conn.commit()
    conn.close()
    return {"status": "locked", "filename": filename, "slot_id": slot_id, "state": "ACCEPTED", "parity_score": p_score, "rpg_tier": rpg_t}


@app.post("/api/skip_render")
def skip_render(body: dict = Body(...)):
    """Toggles skipped state. Skipped => is_locked=0, excluded from synthesis, purged on flush."""
    _RENDERS_CACHE["time"] = 0.0
    filename = body.get("filename", "")
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename parameter")
    meta_path = WORKSPACE_DIR / f"{Path(filename).stem}.meta.json"
    if not meta_path.exists():
        raise HTTPException(status_code=404, detail="Metadata for render not found on disk")
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT is_skipped FROM slot_locks WHERE filename = ?", (filename,))
    row = cur.fetchone()
    new_state = 0 if (row and row[0] == 1) else 1
    if row:
        cur.execute("UPDATE slot_locks SET is_skipped = ?, is_locked = CASE WHEN ?=1 THEN 0 ELSE is_locked END WHERE filename = ?",
                    (new_state, new_state, filename))
    else:
        raw_t = data.get("tier", "T1")
        t_key = norm_tier(raw_t)
        cur.execute("""INSERT OR REPLACE INTO slot_locks
            (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status,
             training_caption, active_lora_stack, set_id, set_name, is_locked, is_archived,
             composite_parity_score, rpg_tier, is_skipped)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,0,0,0.0,'',?)""",
            (int(data.get("slot_id", 0)), t_key, filename, data.get("crop_filename", f"crop_{filename}"),
             data.get("dermal_pore_score", 0.0), data.get("rg_color_ratio", 1.0), data.get("culling_status", "PASS"),
             data.get("training_caption", ""), json.dumps(data.get("active_lora_stack", [])),
             data.get("set_id", "default"), data.get("set_name", "Primary Recipe"), new_state))
    conn.commit()
    conn.close()
    return {"status": "skipped" if new_state else "unskipped", "filename": filename}


@app.post("/api/crown_slot")
def crown_slot(body: dict = Body(...)) -> dict:
    """Locks the chosen render and skips all other workspace renders for the same slot_id."""
    filename = body.get("filename", "")
    slot_id = int(body.get("slot_id", 0))
    if not filename:
        raise HTTPException(status_code=400, detail="Missing filename parameter")
    res = lock_render({"filename": filename, "slot_id": slot_id})
    if res.get("state") == "REJECTED":
        res = lock_render({"filename": filename, "slot_id": slot_id})

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT filename, is_skipped FROM slot_locks")
    skip_map = {r[0]: bool(r[1]) for r in cur.fetchall()}
    conn.close()

    skipped_list = []
    for mf in WORKSPACE_DIR.glob("*.meta.json"):
        try:
            d = json.loads(mf.read_text(encoding="utf-8"))
            other = d.get("filename", "")
            if other and other != filename and int(d.get("slot_id", -1)) == slot_id:
                if not skip_map.get(other, False):
                    skip_render({"filename": other})
                skipped_list.append(other)
        except Exception:
            pass
    return {"status": "crowned", "winner": filename, "skipped": skipped_list}


_ZIT_COMPAT_CACHE: Dict[str, tuple] = {}


def _is_zit_compatible_lora(lora_path: Path) -> bool:
    """Checks safetensors header keys to ensure a LoRA targets ZIT/Lumina2 (diffusion_model/layers_/noise_refiner)
    rather than FLUX (single_blocks/double_blocks) or SDXL."""
    try:
        mtime = lora_path.stat().st_mtime
        key = str(lora_path)
        cached = _ZIT_COMPAT_CACHE.get(key)
        if cached and cached[0] == mtime:
            return cached[1]
        import struct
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
    catalog = {}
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


def find_lora_in_catalog(query: str, catalog: dict = None) -> Optional[str]:
    """Fuzzy matches a search term against all safetensors in the ComfyUI LoRAs folder."""
    if catalog is None:
        catalog = get_tagged_lora_catalog()
    q_clean = query.lower().strip().replace(" ", "_")
    q_norm = re.sub(r"[\s_\-]+", "_", query.lower().strip())
    all_files = []
    for items in catalog.values():
        all_files.extend(items)

    # 1. Exact, stem, or normalized substring match
    for f in all_files:
        f_low = f.lower()
        f_norm = re.sub(r"[\s_\-]+", "_", f_low)
        if q_clean == f_low or q_clean == Path(f_low).stem or q_norm == f_norm or q_norm == Path(f_norm).stem:
            return f
        if len(q_norm) >= 4 and q_norm in f_norm:
            return f

    # 2. Match individual tokens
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


GUIDANCE_CATEGORY_TRIGGERS = {
    "experimental": "Experimental",
    "detailer": "Detailer",
    "lighting": "Lighting",
    "realism": "Realism",
    "skin": "Skin",
    "photo": "Photo",
    "xxx": "XXX",
}
GUIDANCE_FRESH_WORDS = re.compile(r"\b(fresh|completely new|brand new|never used|new loras?|different loras?|new stack)\b")
GUIDANCE_STOPWORDS = {
    "more", "less", "different", "better", "the", "a", "an", "experimental", "detailer", "lighting",
    "realism", "skin", "completely", "fresh", "new", "out", "all", "any", "something", "anything", "some", "to",
}


def _positive_guidance_lines(notes: str) -> List[str]:
    """Guidance lines that are not pure dislikes (so 'Dislike: skin tone' never triggers a skin LoRA)."""
    out = []
    for line in notes.splitlines():
        ll = line.strip().lower()
        if not ll or re.match(r"^(dislike|hate|avoid|don'?t like)", ll):
            continue
        out.append(ll)
    return out


def extract_director_slots(notes: str, tier: Optional[str] = None) -> List[int]:
    """Parses 'slots: 25, 27,28 and 30' / 'slot #31' style lists. Filters to the tier's slot range."""
    found: List[int] = []
    for m in re.finditer(r"slots?\s*[:#]?\s*((?:\d+\s*(?:,|and|&|-)?\s*)+)", notes.lower()):
        seg = m.group(1)
        if "-" in seg and re.fullmatch(r"\s*\d+\s*-\s*\d+\s*", seg):
            a, b = [int(x) for x in re.findall(r"\d+", seg)]
            found.extend(range(min(a, b), max(a, b) + 1))
        else:
            found.extend(int(x) for x in re.findall(r"\d+", seg))
    valid = set(TIER_SLOT_BLUEPRINTS.get(tier, {}).get("slots", range(0, 65))) if tier else set(range(0, 65))
    seen, out = set(), []
    for s in found:
        if s in valid and s not in seen:
            seen.add(s)
            out.append(s)
    return out


def parse_banned_loras(notes: str, catalog: dict = None) -> List[str]:
    """Finds LoRAs the director wants banned/dropped (e.g., 'don't use famegrid', 'remove famegrid', 'ban kodak')."""
    if catalog is None:
        catalog = get_tagged_lora_catalog()
    banned = []
    patterns = [
        r"(?:don'?t\s+use|do\s+not\s+use|stop\s+using|never\s+use|no\s+more|remove|drop|ban|exclude)\s+([a-zA-Z0-9_\-\.\s]+?)(?:anymore|again|\n|$|,|\.)",
        r"(?:dislike\s*:\s*lora\s+)([a-zA-Z0-9_\-\.\s]+)"
    ]
    for pat in patterns:
        for match in re.finditer(pat, notes.lower()):
            raw_target = match.group(1).strip()
            # Clean up target keyword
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
        pattern = (rf"(?:(?:try|use|test|want|explore|apply|add|can|switch\s+to)\s+(?:a\s+|an\s+|different\s+|some\s+|cinematic\s+)?{trig_kw}"
                   rf"|{trig_kw}\s+(?:loras?|stack|helper))")
        if re.search(pattern, joined) and cat_name not in cats:
            cats.append(cat_name)
    banned = parse_banned_loras(notes)
    return {"categories": cats, "fresh": bool(GUIDANCE_FRESH_WORDS.search(joined)), "banned_loras": banned}


MAX_HELPER_LORAS = 4  # 1 baseline character LoRA (master_identity) + max 4 helper LoRAs = 5 max total
MAX_BATCH_PER_ROUND = 40  # Hard cap: supports 31-render half-tier cross-tier sweeps


def deduplicate_lora_stack(loras: list, max_loras: int = MAX_HELPER_LORAS) -> list:
    """Ensures each LoRA file appears at most once in a stack and enforces the helper LoRA hard cap.
    If duplicates exist, merges or keeps the latest/highest weight entry."""
    seen = {}
    deduped = []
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


def _sync_global_stack_across_tiers(base_recipe: dict, global_loras: list) -> dict:
    """Sanitize and mirror one locked LoRA stack identically across T1-T5 and set_a/b/c."""
    sanitized = []
    for entry in global_loras or []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("lora") or "").strip()
        if not name or name == "None":
            continue
        try:
            sm = round(max(0.0, min(2.0, float(entry.get("strength_model", 0.3)))), 2)
        except (TypeError, ValueError):
            sm = 0.3
        try:
            sc_raw = entry.get("strength_clip")
            sc = round(max(0.0, min(2.0, float(sc_raw if sc_raw is not None else sm * 0.5))), 2)
        except (TypeError, ValueError):
            sc = round(sm * 0.5, 2)
        sanitized.append({
            "lora": name,
            "strength_model": sm,
            "strength_clip": sc,
            "enabled": bool(entry.get("enabled", True)),
            "role": str(entry.get("role") or "unified global stack").strip(),
        })
    clean_stack = deduplicate_lora_stack(sanitized, MAX_HELPER_LORAS)
    base_recipe["global_stack"] = copy.deepcopy(clean_stack)
    tiers = base_recipe.setdefault("tiers", {})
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
    return base_recipe


def _save_and_broadcast_unified_recipe(base_recipe: dict) -> str:
    """Atomically write RECIPE_PATH, mirror to dataset_450 & ComfyUI node copies, and reload ComfyUI."""
    temp_path = RECIPE_PATH.with_suffix(".tmp")
    temp_path.write_text(json.dumps(base_recipe, indent=2, ensure_ascii=False), encoding="utf-8")
    temp_path.replace(RECIPE_PATH)
    for copy_target in (DATASET_450_RECIPE_PATH, COMFY_NODE_RECIPE_PATH):
        if copy_target.parent.exists():
            try:
                shutil.copy2(RECIPE_PATH, copy_target)
            except Exception:
                pass
    try:
        req = urllib.request.Request(
            f"{COMFY_URL}/vespera/tier_recipes/revert",
            data=json.dumps({"phase": "Phase 1"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            if resp.status == 200:
                return "Success: ComfyUI LoRA Loader Reloaded Live!"
    except Exception as e:
        return f"Offline / Manual Revert Required ({e})"
    return "Skipped (ComfyUI non-200)"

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

def parse_and_apply_director_guidance(notes: str, tier_def: dict, loras_list: list, set_key: str = "set_a",
                                      used_pool: Optional[set] = None, exclude_pool: Optional[set] = None,
                                      set_index: int = 0, pinned_loras: Optional[set] = None) -> list:
    """Natural Language semantic parser for Director Guidance overrides.
    - Slider tweaks ('boost zeta to 0.35'), explicit swaps ('swap zeta for famegrid')
    - EVERY requested category (experimental/detailer/lighting/realism/skin) is applied, one LoRA per category
    - 'fresh/new' intent excludes every LoRA in `exclude_pool`
    - `used_pool` is shared across sets so no two sets receive the same exploratory LoRA
    - Body_* LoRAs are never replaced (they are the tier's anatomy foundation); max 3 LoRAs per set.
    - Pinned LoRAs are immutable and protected from swaps/replacements.
    """
    updated_loras = copy.deepcopy(loras_list)
    notes_lower = notes.lower()
    catalog = get_tagged_lora_catalog()
    used_pool = used_pool if used_pool is not None else set()
    exclude_pool = set(exclude_pool) if exclude_pool else set()
    pinned_loras = set(pinned_loras) if pinned_loras else set()

    # 0. Strip any banned LoRAs requested by Director ("don't use famegrid anymore", "remove famegrid", etc.)
    banned = parse_banned_loras(notes, catalog)
    if banned:
        exclude_pool.update(banned)
        updated_loras = [e for e in updated_loras if e.get("lora") not in banned or e.get("lora") in pinned_loras]

    # 1. Explicit swaps (must run before slider adjustments so swapped LoRA can also be boosted/lowered in same note)
    swap_matches = re.findall(r"(?:swap|replace)\s+([a-zA-Z0-9_\-\s]+?)\s+(?:for|with)\s+([a-zA-Z0-9_\-\s]+?)(?=$|,|\n|\bboost\b|\bincrease\b|\bease\b|\blower\b|\breduce\b|\bset\b)", notes_lower)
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

    # 2. Slider adjustments (Handles natural language, inverted phrasing, ranges, and conversational director notes)
    # Examples: "bring age slider down to .05", "age slider needs to be brought down to about 0.37", "around .20-.25 for age slider"
    extracted_slider_commands = []
    val_pattern = r"([0-9]*\.?[0-9]+(?:\s*-\s*[0-9]*\.?[0-9]+)?)"
    
    # 2a. Conversational range/target: "around .20-.25 for [the] age slider"
    for v_str, t_str in re.findall(r"(?:more like|around|about)\s+" + val_pattern + r"\s+for\s+(?:the\s+)?([a-zA-Z0-9_\-\s]+)", notes_lower):
        extracted_slider_commands.append((t_str.strip(), v_str.strip()))
        
    # 2b. Inverted subject-first: "[Slot #XX: ] [target] needs to be / should be / is / brought down to/at/around/about [val]"
    p_inverted = r"([a-zA-Z0-9_\-\s]+?)\s+(?:needs to be|should be|must be|is)?\s*(?:brought|lowered|increased|boosted|set|dialed|adjusted|cut|cranked)?\s*(?:down|up)?\s*(?:to\s+about|to\s+around|to|at|around|about)\s+" + val_pattern
    for t_str, v_str in re.findall(p_inverted, notes_lower):
        clean_t = re.sub(r'.*?(?:slot\s*#?[0-9]+(?:\s*\([a-z]\))?[:\s\-]*)', '', t_str).strip()
        clean_t = re.sub(r'^(?:the\s+|and\s+|ok\s+|please\s+)', '', clean_t).strip()
        extracted_slider_commands.append((clean_t, v_str.strip()))

    # 2c. Imperative verb-first: "bring/lower/set/drop/dial [target] (down/up)? to/at/around/about [val]"
    p_imperative = r"(?:boost|increase|ease off|lower|reduce|set|bring|drop|turn|dial|crank|cut|put|keep)\s+(?:down\s+|up\s+)?(?:the\s+)?([a-zA-Z0-9_\-\s]+?)\s+(?:down\s+|up\s+)?(?:to\s+about|to\s+around|to|at|around|about)\s+" + val_pattern
    for t_str, v_str in re.findall(p_imperative, notes_lower):
        clean_t = re.sub(r'^(?:the\s+|and\s+|ok\s+|please\s+)', '', t_str).strip()
        extracted_slider_commands.append((clean_t, v_str.strip()))

    for target_name, val_str in extracted_slider_commands:
        if not target_name or len(target_name) < 2:
            continue
        try:
            if '-' in val_str:
                parts = [float(x.strip()) for x in val_str.split('-') if x.strip()]
                val = sum(parts) / len(parts) if parts else 0.25
            else:
                val = float(val_str)
            matched_any = False
            for entry in updated_loras:
                if match_lora_name(target_name, entry.get("lora", "")):
                    entry["strength_model"] = round(val, 2)
                    entry["strength_clip"] = round(val * 0.5, 2)
                    matched_any = True
            
            # If the slider LoRA is in catalog but not currently active in this set, inject it if capacity allows
            if not matched_any:
                cat_match = find_lora_in_catalog(target_name.strip(), catalog)
                if cat_match and len(updated_loras) < 4:
                    updated_loras.append({
                        "lora": cat_match,
                        "strength_model": round(val, 2),
                        "strength_clip": round(val * 0.5, 2),
                        "role": f"injected per director slider command: {target_name.strip()}"
                    })
                    used_pool.add(cat_match)
        except ValueError:
            pass

    # 3. Category exploration - ALL requested categories (or round-robin when only 'fresh' is requested)
    intent = parse_guidance_intent(notes)
    categories = list(intent["categories"])
    if intent["fresh"] and not categories:
        categories = ["Experimental", "Detailer", "Realism", "Lighting", "Skin"]
    if categories:
        k = set_index % len(categories)
        categories = categories[k:] + categories[:k]  # rotate so different sets explore different categories
    max_new = 2 if not intent["categories"] else min(len(categories), 3)

    new_names: set = set()

    def _replaceable_index() -> Optional[int]:
        # replace from the end, never touch Body_* / Body-* anatomy LoRAs, pinned LoRAs, or LoRAs we just injected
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
        entry = {"lora": chosen, "strength_model": 0.24, "strength_clip": 0.12, "enabled": True,
                 "role": f"exploratory {cat_name.lower()} stack per director guidance"}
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

    # 4. Direct named LoRA injections ("try famegrid", "use eyedetail")
    for dm in re.findall(r"(?:try|use|add|include|apply)\s+([a-zA-Z0-9_\-]+)", "\n".join(_positive_guidance_lines(notes))):
        if dm in GUIDANCE_STOPWORDS or len(dm) < 4:
            continue
        found = find_lora_in_catalog(dm, catalog)
        if found and found not in exclude_pool and found not in {e.get("lora") for e in updated_loras}:
            entry = {"lora": found, "strength_model": 0.25, "strength_clip": 0.12, "enabled": True,
                     "role": f"injected per director request: {dm}"}
            if len(updated_loras) < MAX_HELPER_LORAS:
                updated_loras.append(entry)
            else:
                idx = _replaceable_index()
                if idx is not None:
                    updated_loras[idx] = entry
            used_pool.add(found)
            new_names.add(found)

    return deduplicate_lora_stack(updated_loras)


def flush_and_archive_champions() -> Tuple[int, int]:
    """Moves locked champions to Golden Vault and ai-toolkit; permanently deletes rejected renders."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, 
               culling_status, training_caption, active_lora_stack, set_id, set_name, composite_parity_score, rpg_tier, director_note 
        FROM slot_locks WHERE is_locked = 1
    """)
    locked_rows = cur.fetchall()
    
    archived_count = 0
    locked_stems = set()

    for row in locked_rows:
        sid, tier, fname, crop_fname, pore_s, rg_r, cull_st, cap_txt, lora_st, set_id, set_name, comp_p, rpg_t, dir_note = row
        stem = Path(fname).stem
        locked_stems.add(stem)

        tier_vault = GOLDEN_ANCHOR_DIR / tier
        tier_vault.mkdir(parents=True, exist_ok=True)
        tier_crops = tier_vault / "crops"
        tier_crops.mkdir(parents=True, exist_ok=True)
        
        tier_export = DATASET_EXPORT_DIR / tier
        tier_export.mkdir(parents=True, exist_ok=True)

        src_img = WORKSPACE_DIR / fname
        if src_img.exists():
            shutil.copy2(src_img, tier_vault / fname)
            shutil.copy2(src_img, tier_export / fname)

        src_meta = WORKSPACE_DIR / f"{stem}.meta.json"
        if src_meta.exists():
            shutil.copy2(src_meta, tier_vault / f"{stem}.meta.json")

        src_txt = WORKSPACE_DIR / f"{stem}.txt"
        if src_txt.exists():
            shutil.copy2(src_txt, tier_vault / f"{stem}.txt")
            shutil.copy2(src_txt, tier_export / f"{stem}.txt")

        src_crop = CROPS_DIR / crop_fname
        if src_crop.exists():
            shutil.copy2(src_crop, tier_crops / crop_fname)

        cur.execute("""
            INSERT OR REPLACE INTO golden_champions 
            (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, 
             culling_status, training_caption, active_lora_stack, set_id, set_name, vault_path, composite_parity_score, rpg_tier, director_note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            sid, tier, fname, crop_fname, pore_s, rg_r, cull_st, cap_txt, lora_st, set_id, set_name, str(tier_vault / fname), comp_p or 0.0, rpg_t or "S", dir_note or ""
        ))
        archived_count += 1

    cur.execute("SELECT COUNT(*) FROM slot_locks WHERE is_skipped = 1")
    skipped_n = cur.fetchone()[0]
    synth_log(f"FLUSH: {skipped_n} skipped renders purged with batch")
    cur.execute("DELETE FROM slot_locks")
    conn.commit()
    conn.close()

    purged_count = 0
    for p in WORKSPACE_DIR.glob("*.*"):
        if p.is_dir() or p.name.startswith("."):
            continue
        try:
            p.unlink()
            purged_count += 1
        except Exception:
            pass

    if CROPS_DIR.exists():
        for cp in CROPS_DIR.glob("*.*"):
            if cp.is_dir() or cp.name.startswith("."):
                continue
            try:
                cp.unlink()
                purged_count += 1
            except Exception:
                pass

    return archived_count, purged_count


TIER_SWEEP_MODES = {
    "T1": "🎯 Tier 1: Identity Anchors (Slots 0-14, 15 Poses)",
    "T2": "🔥 Tier 2: Raw Anatomy & Boudoir (Slots 15-24, 10 Poses)",
    "T3": "👗 Tier 3: Wardrobe Agnosticism (Slots 25-39, 15 Poses)",
    "T4": "🌐 Tier 4: 3D Spatial Awareness (Slots 40-49, 10 Poses)",
    "T5": "📸 Tier 5: Candid Lifestyle & Micro-Expressions (Slots 50-64, 15 Poses)",
}


API_PROMPT_TEMPLATE_PATH = BASE_DIR / "data" / "phase1_api_prompt_template.json"
API_PROMPT_TEMPLATE_FACEDETAILER_PATH = BASE_DIR / "data" / "phase1_api_prompt_template_facedetailer.json"


def trigger_comfy_auto_queue(
    batch_count: int = 30,
    updated_recipe: dict = None,
    active_tier: str = "T1",
    targeted_slots: Optional[List[int]] = None,
    workflow_mode: str = "standard",
) -> str:
    """Fetches selected workflow template (or ComfyUI history fallback), updates recipe & tier, and queues batch_count prompts sequentially."""
    batch_count = max(1, min(MAX_BATCH_PER_ROUND, int(batch_count)))
    mode = str(workflow_mode or "standard").strip().lower()
    tpl_path = API_PROMPT_TEMPLATE_FACEDETAILER_PATH if mode == "facedetailer" else API_PROMPT_TEMPLATE_PATH
    try:
        base_prompt_graph = None
        if tpl_path.exists():
            try:
                base_prompt_graph = json.loads(tpl_path.read_text(encoding="utf-8"))
            except Exception:
                base_prompt_graph = None
        if not base_prompt_graph:
            try:
                req_hist = urllib.request.Request(f"{COMFY_URL}/history", headers={"User-Agent": "VesperaCurationStudio"})
                with urllib.request.urlopen(req_hist, timeout=3.0) as resp:
                    hist = json.loads(resp.read().decode("utf-8"))
                if hist:
                    for pid in reversed(list(hist.keys())):
                        p_item = hist[pid].get("prompt")
                        if p_item and len(p_item) >= 3 and isinstance(p_item[2], dict):
                            cand = p_item[2]
                            if any(n.get("class_type") == "ZITMatrixSequencerNode" for n in cand.values()):
                                base_prompt_graph = copy.deepcopy(cand)
                                break
            except Exception:
                pass

        if not base_prompt_graph:
            return "Auto-queue failed: No workflow template or previous prompt in ComfyUI history found."

        if updated_recipe:
            recipe_str = json.dumps(updated_recipe)
            for nid, ninfo in base_prompt_graph.items():
                inputs = ninfo.get("inputs", {})
                if "live_recipe_json" in inputs:
                    inputs["live_recipe_json"] = recipe_str

        if str(active_tier or "").upper() == "ALL" and not targeted_slots:
            targeted_slots = [0, 2, 5, 15, 17, 20, 25, 27, 30, 40, 42, 45, 50, 52, 55]

        tier_mode_map = TIER_SWEEP_MODES
        for nid, ninfo in base_prompt_graph.items():
            inputs = ninfo.get("inputs", {})
            ctype = ninfo.get("class_type", "")
            if ctype == "ZITMatrixSequencerNode" and "sweep_mode" in inputs:
                if active_tier in tier_mode_map:
                    inputs["sweep_mode"] = tier_mode_map[active_tier]
            if ctype == "ZITHyperLoRALoader":
                inputs["weight_jitter_bracket"] = 0.0
                if "tier_override" in inputs:
                    inputs["tier_override"] = "Auto (From Tag)"
                if "set_exploration_mode" in inputs:
                    inputs["set_exploration_mode"] = "Bypass Sets (Use Raw Tier Recipe)"

        seed_nodes = []
        current_base_seed = 0
        for nid, ninfo in base_prompt_graph.items():
            inputs = ninfo.get("inputs", {})
            ctype = ninfo.get("class_type", "")
            if "seed" in inputs and isinstance(inputs["seed"], int):
                seed_nodes.append((nid, "seed"))
                current_base_seed = max(current_base_seed, inputs["seed"])
            if "master_seed" in inputs and isinstance(inputs["master_seed"], int):
                seed_nodes.append((nid, "master_seed"))
                current_base_seed = max(current_base_seed, inputs["master_seed"])
            if ctype == "PrimitiveNode" and "value" in inputs and isinstance(inputs["value"], int):
                seed_nodes.append((nid, "value"))
                current_base_seed = max(current_base_seed, inputs["value"])

        # Guard against wild 14-digit random seeds: clamp base seeds to sequential reproducible ranges
        if current_base_seed > 100000:
            current_base_seed = current_base_seed % 1000 + 1000

        start_seed = current_base_seed + 1
        queued_count = 0
        last_queued_id = ""

        for i in range(batch_count):
            p_graph = copy.deepcopy(base_prompt_graph)
            this_seed = start_seed + i
            for nid, field in seed_nodes:
                p_graph[nid]["inputs"][field] = this_seed

            if targeted_slots:
                tgt_slot = targeted_slots[i % len(targeted_slots)]
                for nid, ninfo in p_graph.items():
                    if ninfo.get("class_type") == "ZITMatrixSequencerNode":
                        p_inputs = ninfo.get("inputs", {})
                        p_inputs["sweep_mode"] = "🎲 Single Slot Direct Index"
                        p_inputs["direct_slot_index"] = tgt_slot

            req_data = json.dumps({"prompt": p_graph, "client_id": "vespera_curation_studio"}).encode("utf-8")
            req = urllib.request.Request(
                f"{COMFY_URL}/prompt",
                data=req_data,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=5.0) as resp:
                res_data = json.loads(resp.read().decode("utf-8"))
                last_queued_id = str(res_data.get("prompt_id", "OK"))
                queued_count += 1

        try:
            last_used_seed = start_seed + max(0, queued_count - 1)
            for nid, field in seed_nodes:
                base_prompt_graph[nid]["inputs"][field] = last_used_seed
            API_PROMPT_TEMPLATE_PATH.write_text(json.dumps(base_prompt_graph, indent=2), encoding="utf-8")
        except Exception:
            pass

        target_info = f" (Targeted Slots: {targeted_slots})" if targeted_slots else ""
        return f"Success: Queued {queued_count} renders for {active_tier}{target_info} (Seeds {start_seed}..{start_seed + queued_count - 1}, Last ID: {last_queued_id[:8]}...)"
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode("utf-8") if hasattr(e, "read") else str(e)
        return f"Auto-queue failed (HTTP {e.code}): {err_msg}"
    except Exception as e:
        return f"Auto-queue failed: {e}"


def evaluate_with_vision_llm(
    top_items: list,
    bottom_items: list,
    director_guidance: str,
    tier_def: dict,
    active_tier: str = "T1",
    leaderboard_text: str = "",
    progress_cb: Optional[Any] = None,
    banned_loras: Optional[set] = None,
    preferred_text_model: Optional[str] = None,
    middle_items: Optional[list] = None,
    pinned_loras: Optional[set] = None,
    mutation_mode: str = "balanced",
    phase1_mode: bool = True
) -> dict:
    """Grounded two-stage evaluation (canary -> per-image analysis -> validated synthesis).
    See vision_synthesis.py. Raises RuntimeError if the model cannot be shown to see the images."""
    vision_model = get_available_vision_model()

    char_sheet = {}
    for cp_ in (EVOLVED_CHAR_PATH, BASE_CHAR_PATH):
        if cp_.exists():
            try:
                char_sheet = json.loads(cp_.read_text(encoding="utf-8"))
                break
            except Exception:
                pass

    chosen_pref = preferred_text_model or os.environ.get("VESPERA_SYNTH_MODEL", "hermes3:8b")
    text_model = vision_synthesis.pick_text_model(vision_model, chosen_pref)

    catalog = get_tagged_lora_catalog()
    if banned_loras:
        for cat, names in catalog.items():
            catalog[cat] = [n for n in names if n not in banned_loras]

    dossier = vision_synthesis.run_synthesis(
        items_top=top_items,
        items_middle=middle_items or [],
        items_bottom=bottom_items,
        director_guidance=director_guidance or "",
        tier_def=tier_def,
        active_tier=active_tier,
        leaderboard_text=leaderboard_text,
        char_sheet=char_sheet,
        catalog=catalog,
        vision_model=vision_model,
        text_model=text_model,
        crops_dir=CROPS_DIR,
        vault_crops_dir=GOLDEN_ANCHOR_DIR / active_tier / "crops",
        workspace_dir=WORKSPACE_DIR,
        pinned_loras=pinned_loras,
        banned_loras=banned_loras,
        mutation_mode=mutation_mode,
        phase1_mode=phase1_mode,
        progress_cb=progress_cb,
    )
    dossier["inspected_crops"] = [
        {"type": a["role"], "rpg_tier": a.get("rpg_tier"), "filename": a["crop_filename"], "slot_id": a.get("slot_id")}
        for a in dossier.get("per_image_analysis", []) if a.get("face")
    ]
    dossier["active_tier"] = active_tier
    dossier["director_guidance"] = director_guidance
    return dossier


@app.post("/api/synthesize_recipe")
def synthesize_recipe(body: dict = Body(default={})):
    """Multimodal Vision Synthesis Engine:
    1. Inspects locked champion crops using local vision model across 7 biometric dimensions.
    2. Applies vision model's calibrated slider adjustments and director guidance.
    3. Saves latest dossier to data/latest_synthesis_dossier.json.
    4. Writes tier_lora_recipes_phase1.json and broadcasts to ComfyUI.
    5. Flushes locked champions into Golden Vault & ai-toolkit; purges rejected renders.
    6. Automatically queues the next batch in ComfyUI based on user's batch_count.
    """
    guidance_notes = body.get("guidance_notes", "")
    effective_guidance = guidance_notes.strip()
    auto_queue = body.get("auto_queue", True)
    batch_count = max(1, min(MAX_BATCH_PER_ROUND, int(body.get("batch_count", 30))))
    active_tier = str(body.get("active_tier", "ALL") or "ALL").upper().strip()
    mutation_mode = body.get("mutation_mode", "balanced")      # micro | balanced | wild
    lora_pins = body.get("lora_pins", {}) or {}                # {"file.safetensors": "pin"|"ban"}
    pinned_lora_names = {k for k, v in lora_pins.items() if v == "pin"}
    banned_lora_names = {k for k, v in lora_pins.items() if v == "ban"}
    inject_loras = body.get("inject_loras", []) or []          # ["file.safetensors", ...]
    raw_target_slots = [int(s) for s in (body.get("target_slots") or []) if str(s).isdigit()]
    valid_tier_slots = set() if active_tier == "ALL" else set(TIER_SLOT_BLUEPRINTS.get(active_tier, {}).get("slots", []))
    target_slots_override = [s for s in raw_target_slots if not valid_tier_slots or s in valid_tier_slots]
    if raw_target_slots and not target_slots_override:
        synth_log(f"IGNORED OUT-OF-TIER SLOTS {raw_target_slots} for {active_tier} (valid={sorted(valid_tier_slots)})")
    preferred_text_model = body.get("text_model") or body.get("preferred_text_model")
    pinned_snapshot = {}   # filled below

    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, 
               active_lora_stack, set_id, set_name, is_locked, rpg_tier, is_skipped, director_note 
        FROM slot_locks
    """)
    rows = cur.fetchall()
    conn.close()
    locks_map = {r[2]: {"is_locked": bool(r[9]), "rpg_tier": r[10] or "B", "is_skipped": bool(r[11]), "director_note": r[12] or ""} for r in rows}

    if not RECIPE_PATH.exists():
        raise HTTPException(status_code=500, detail="Target recipe JSON not found on disk")

    with open(RECIPE_PATH, "r", encoding="utf-8") as f:
        base_recipe = json.load(f)

    if active_tier != "ALL" and active_tier not in base_recipe.get("tiers", {}):
        active_tier = "T1"

    if base_recipe.get("global_stack"):
        _sync_global_stack_across_tiers(base_recipe, base_recipe["global_stack"])

    seed_tier_key = "T1" if active_tier == "ALL" else active_tier
    tier_def = copy.deepcopy(base_recipe.setdefault("tiers", {}).setdefault(seed_tier_key, {"sets": {}, "loras": []}))

    # Gather workspace renders and match their assigned RPG tier
    if active_tier == "ALL":
        meta_files = list(WORKSPACE_DIR.glob("*.meta.json"))
    else:
        meta_files = list(WORKSPACE_DIR.glob(f"{active_tier}_Slot*.meta.json"))
        if not meta_files:
            all_metas = list(WORKSPACE_DIR.glob("*.meta.json"))
            # If requested tier has zero files on disk, auto-detect active tier present in workspace
            present_tiers = []
            for mf in all_metas:
                try:
                    tk = norm_tier(json.loads(mf.read_text(encoding="utf-8")).get("tier", ""))
                    if tk and tk not in present_tiers:
                        present_tiers.append(tk)
                except Exception:
                    pass
            if active_tier not in present_tiers and len(present_tiers) == 1:
                active_tier = present_tiers[0]
                tier_def = copy.deepcopy(base_recipe.get("tiers", {}).get(active_tier, {}))
            meta_files = all_metas

    if not meta_files:
        # If no workspace renders exist on disk, allow auto-queuing next batch without blocking
        queue_result = "No workspace renders to synthesize."
        if auto_queue:
            queue_result = trigger_comfy_auto_queue(
                batch_count=batch_count,
                updated_recipe=base_recipe,
                active_tier=active_tier,
                targeted_slots=target_slots_override if target_slots_override else None,
                workflow_mode=str(body.get("workflow_mode") or "standard"),
            )
        return {
            "status": "success",
            "message": f"Workspace empty. Queued batch of {batch_count} renders in {active_tier} in ComfyUI.",
            "archived_count": 0,
            "purged_count": 0,
            "comfy_broadcast": "Skipped (no workspace renders)",
            "auto_queue_status": queue_result,
            "dossier": {},
            "guidance_applied": effective_guidance if effective_guidance else "None"
        }

    all_workspace_items = []
    locked_items = []
    for mf in meta_files:
        try:
            m_data = json.loads(mf.read_text(encoding="utf-8"))
            m_fname = m_data.get("filename", mf.stem + ".png")
            raw_t = m_data.get("tier", "T1")
            t_key = norm_tier(raw_t)
            if active_tier != "ALL" and t_key != active_tier:
                continue

            lk_info = locks_map.get(m_fname, {})
            if lk_info.get("is_skipped"):
                continue
            r_tier = (m_data.get("rpg_tier") or lk_info.get("rpg_tier") or "").upper()
            if r_tier not in ["S", "A", "B", "C", "F"]:
                r_tier = ""
            is_locked = lk_info.get("is_locked", False)

            item_obj = {
                "slot_id": int(m_data.get("slot_id", 0)),
                "tier": t_key,
                "filename": m_fname,
                "crop_filename": m_data.get("crop_filename", f"crop_{m_fname}"),
                "dermal_pore_score": float(m_data.get("dermal_pore_score", 0.0)),
                "rg_color_ratio": float(m_data.get("rg_color_ratio", 1.0)),
                "active_lora_stack": m_data.get("active_lora_stack", []),
                "set_id": m_data.get("set_id", "default"),
                "set_name": m_data.get("set_name", "Primary Recipe"),
                "is_locked": is_locked,
                "rpg_tier": r_tier,
                "director_note": m_data.get("director_note") or lk_info.get("director_note") or ""
            }
            all_workspace_items.append(item_obj)
            if is_locked:
                locked_items.append(item_obj)
        except Exception:
            pass

    if not all_workspace_items:
        queue_result = "No matching tier renders to synthesize."
        if auto_queue:
            queue_result = trigger_comfy_auto_queue(
                batch_count=batch_count,
                updated_recipe=base_recipe,
                active_tier=active_tier,
                targeted_slots=target_slots_override if target_slots_override else None,
                workflow_mode=str(body.get("workflow_mode") or "standard"),
            )
        return {
            "status": "success",
            "message": f"No renders matched tier {active_tier}. Queued {batch_count} renders in ComfyUI.",
            "archived_count": 0,
            "purged_count": 0,
            "comfy_broadcast": "Skipped",
            "auto_queue_status": queue_result,
            "dossier": {},
            "guidance_applied": effective_guidance if effective_guidance else "None"
        }

    # 1. Aggregate all individual card notes across the active workspace
    card_critiques = []
    for it in all_workspace_items:
        dnote = (it.get("director_note") or "").strip()
        if dnote:
            card_critiques.append(f"Slot #{it['slot_id']} ({it.get('rpg_tier') or 'Tier-B'}): {dnote}")

    guidance_sections = []
    if guidance_notes.strip():
        guidance_sections.append(guidance_notes.strip())
    if card_critiques:
        guidance_sections.append("DIRECTOR CARD CRITIQUES:\n" + "\n".join(card_critiques))

    effective_guidance = "\n\n".join(guidance_sections).strip()

    # Partition ALL explicitly rated or director-noted cards into 3 buckets:
    # - top_candidates (chosen): S, A, or locked
    # - middle_candidates (middle): B-tier, or unrated cards carrying a director note
    # - bottom_candidates (rejected): C or F
    top_candidates = [it for it in all_workspace_items if it["rpg_tier"] in ["S", "A"] or it["is_locked"]]
    middle_candidates = [
        it for it in all_workspace_items
        if not it["is_locked"] and (
            it["rpg_tier"] == "B" or (it["rpg_tier"] == "" and bool((it.get("director_note") or "").strip()))
        )
    ]
    bottom_candidates = [
        it for it in all_workspace_items
        if not it["is_locked"] and it["rpg_tier"] in ["C", "F"]
    ]

    # Only if 0 cards are rated or noted across the entire batch, fall back to top 3 + bottom 3 by OpenCV dermal_pore_score.
    if not top_candidates and not middle_candidates and not bottom_candidates:
        top_candidates = sorted(all_workspace_items, key=lambda x: -x["dermal_pore_score"])[:3]
        top_fnames = {it["filename"] for it in top_candidates}
        remaining = [it for it in all_workspace_items if it["filename"] not in top_fnames]
        bottom_candidates = sorted(remaining, key=lambda x: x["dermal_pore_score"])[:3]

    # Calculate Stack Fitness Leaderboard
    tier_weights = {"S": 4.0, "A": 3.0, "B": 2.0, "C": 1.0, "F": 0.0}
    set_stats = {}
    for it in all_workspace_items:
        sid = it["set_id"]
        set_stats.setdefault(sid, {"name": it["set_name"], "scores": [], "tiers": {"S": 0, "A": 0, "B": 0, "C": 0, "F": 0}})
        t = it["rpg_tier"]
        if t in tier_weights:
            set_stats[sid]["scores"].append(tier_weights[t])
            set_stats[sid]["tiers"][t] += 1

    leaderboard_lines = []
    leaderboard_entries = []
    for sid, sinfo in sorted(set_stats.items(), key=lambda kv: sum(kv[1]["scores"])/len(kv[1]["scores"]) if kv[1]["scores"] else 0, reverse=True):
        avg_s = round(sum(sinfo["scores"]) / len(sinfo["scores"]), 2) if sinfo["scores"] else 0.0
        t_counts = sinfo["tiers"]
        line = f"Set '{sid}' ({sinfo['name']}): Fitness {avg_s}/4.0 [S:{t_counts['S']}, A:{t_counts['A']}, B:{t_counts['B']}, C:{t_counts['C']}, F:{t_counts['F']}]"
        leaderboard_lines.append(line)
        leaderboard_entries.append({
            "set_id": sid,
            "set_name": sinfo["name"],
            "fitness_score": avg_s,
            "tier_counts": t_counts,
            "total_rated": sum(t_counts.values()),
        })
    leaderboard_text = "\n".join(leaderboard_lines)

    # Order ALL rated/noted candidates with director-noted cards prioritized first (no [:3] cap).
    top_items = sorted(top_candidates, key=lambda x: (not bool(x.get("director_note")), x["rpg_tier"] != "S", -x["dermal_pore_score"]))
    middle_items = sorted(middle_candidates, key=lambda x: (not bool(x.get("director_note")), -x["dermal_pore_score"]))
    bottom_items = sorted(bottom_candidates, key=lambda x: (not bool(x.get("director_note")), x["rpg_tier"] != "F", x["dermal_pore_score"]))

    # 1. Run Multimodal Pairwise Contrastive Vision Evaluation with Tier Leaderboard
    try:
        set_synth_stage(f"Synthesizing {active_tier} (Evaluating {len(top_items) + len(middle_items) + len(bottom_items)} Candidates)")
        try:
            phase1_active = not bool(base_recipe.get("master_identity", {}).get("enabled", False))
            dossier = evaluate_with_vision_llm(
                top_items, bottom_items, effective_guidance, tier_def, active_tier,
                leaderboard_text, progress_cb=set_synth_stage, banned_loras=banned_lora_names,
                preferred_text_model=preferred_text_model, middle_items=middle_items,
                pinned_loras=pinned_lora_names, mutation_mode=mutation_mode, phase1_mode=phase1_active
            )
            dossier["rpg_leaderboard"] = leaderboard_entries
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

        # Save Dossier to disk
        try:
            with open(DOSSIER_PATH, "w", encoding="utf-8") as f:
                json.dump(dossier, f, indent=2)
        except Exception:
            pass

        # Evolve Dynamic Character Sheet (vespera_evolved.json)
        char_sheet = {}
        if EVOLVED_CHAR_PATH.exists():
            try:
                char_sheet = json.loads(EVOLVED_CHAR_PATH.read_text(encoding="utf-8"))
            except Exception:
                pass
        if not char_sheet and BASE_CHAR_PATH.exists():
            try:
                char_sheet = json.loads(BASE_CHAR_PATH.read_text(encoding="utf-8"))
            except Exception:
                pass

        char_sheet["evolution_version"] = char_sheet.get("evolution_version", 1) + 1
        char_sheet["last_updated_tier"] = active_tier

        if effective_guidance:
            lines = [line.strip() for line in effective_guidance.split("\n") if line.strip()]
            for line in lines:
                ll = line.lower()
                if ll.startswith("director card critiques:") or re.match(r"^slot\s*#?\d+", ll):
                    continue
                if re.match(r"^(?:dislike|hate|avoid|don'?t\s+like)s?\s*:", ll):
                    clean_txt = re.sub(r"^(?:dislike|hate|avoid|don'?t\s+like)s?\s*:\s*", "", line, flags=re.I).strip()
                    existing_dis = {x.lower() for x in char_sheet.setdefault("director_dislikes", [])}
                    if clean_txt and clean_txt.lower() not in existing_dis:
                        char_sheet["director_dislikes"].append(clean_txt)
                elif re.match(r"^(?:like|love)s?\s*:", ll):
                    clean_txt = re.sub(r"^(?:like|love)s?\s*:\s*", "", line, flags=re.I).strip()
                    existing_likes = {x.lower() for x in char_sheet.setdefault("director_likes", [])}
                    if clean_txt and clean_txt.lower() not in existing_likes:
                        char_sheet["director_likes"].append(clean_txt)
                elif re.match(r"^(?:want|directive|need)s?\s*:", ll):
                    clean_txt = re.sub(r"^(?:want|directive|need)s?\s*:\s*", "", line, flags=re.I).strip()
                    existing_dir = {x.lower() for x in char_sheet.setdefault("active_aesthetic_directives", [])}
                    if clean_txt and clean_txt.lower() not in existing_dir:
                        char_sheet["active_aesthetic_directives"].append(clean_txt)
                elif len(line) <= 100:
                    existing_dir = {x.lower() for x in char_sheet.setdefault("active_aesthetic_directives", [])}
                    if line.lower() not in existing_dir:
                        char_sheet["active_aesthetic_directives"].append(line)

        prompt_muts = dossier.get("prompt_mutations", {})
        if prompt_muts:
            for pos in prompt_muts.get("positive_additions", []):
                pos_c = str(pos or "").strip()
                existing_dir = {x.lower() for x in char_sheet.setdefault("active_aesthetic_directives", [])}
                if pos_c and len(pos_c) <= 60 and pos_c.lower() not in existing_dir:
                    char_sheet["active_aesthetic_directives"].append(pos_c)
            neg_tags = [t.strip() for t in (char_sheet.get("negative_prompt_anchor", "") or "").split(",") if t.strip()]
            seen_neg = {t.lower() for t in neg_tags}
            for neg in prompt_muts.get("negative_additions", []):
                if vision_synthesis._is_valid_negative_tag(neg):
                    n_clean = neg.strip()
                    if n_clean.lower() not in seen_neg:
                        neg_tags.append(n_clean)
                        seen_neg.add(n_clean.lower())
            if len(neg_tags) > 45:
                neg_tags = neg_tags[:25] + neg_tags[-20:]
            char_sheet["negative_prompt_anchor"] = ", ".join(neg_tags)

        if len(char_sheet.get("active_aesthetic_directives", [])) > 40:
            char_sheet["active_aesthetic_directives"] = char_sheet["active_aesthetic_directives"][-40:]

        char_sheet["calibrated_biometric_anchors"] = dossier.get("biometric_scores", {})
        try:
            with open(EVOLVED_CHAR_PATH, "w", encoding="utf-8") as f:
                json.dump(char_sheet, f, indent=2)
            comfy_char_copy = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data\characters\vespera_evolved.json")
            if comfy_char_copy.parent.exists():
                shutil.copy2(EVOLVED_CHAR_PATH, comfy_char_copy)
        except Exception:
            pass

        # Calculate and store parity scores for locked candidates in SQLite
        comp_score = float(dossier.get("director_compliance_score", 85.0))
        v_scores = dossier.get("biometric_scores", {})
        conn = get_db()
        cur = conn.cursor()
        for item in locked_items:
            cand_p = calculate_composite_parity_score(
                v_scores,
                item.get("dermal_pore_score", 0.0),
                item.get("rg_color_ratio", 1.0),
                comp_score
            )
            cur.execute("UPDATE slot_locks SET composite_parity_score = ? WHERE filename = ?", (cand_p, item["filename"]))
        conn.commit()
        conn.close()

        for _sk, _sv in tier_def.get("sets", {}).items():
            for _l in _sv.get("loras", []):
                if _l.get("lora") in pinned_lora_names:
                    pinned_snapshot[(_sk, _l["lora"])] = (_l.get("strength_model"), _l.get("strength_clip"))

        # 2. Apply Recommended Slider Adjustments to Recipe
        sets_dict = tier_def.get("sets", {})
        before_snapshot = {
            sk: [(l.get("lora"), l.get("strength_model")) for l in sv.get("loras", [])]
            for sk, sv in sets_dict.items()
        }
        adj_list = dossier.get("slider_adjustments", [])

        for adj in adj_list:
            target_set = adj.get("set", tier_def.get("active_set", "set_a"))
            target_lora = adj.get("lora", "")
            new_str = float(adj.get("new_strength", 0.0))

            if target_set in sets_dict:
                for l_entry in sets_dict[target_set].get("loras", []):
                    if target_lora in l_entry.get("lora", "") or l_entry.get("lora", "") in target_lora:
                        l_entry["strength_model"] = round(new_str, 2)
                        l_entry["strength_clip"] = round(new_str * 0.5, 2)

        # 2a. Apply Vision AI Recommended LoRA Swaps / Mutations
        if mutation_mode != "micro":
            lora_swaps = dossier.get("lora_swaps", [])
            for swap in lora_swaps:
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
                            entry["lora"] = new_l
                            entry["strength_model"] = m_str
                            entry["strength_clip"] = c_str
                            entry["role"] = role_desc
                            swapped = True
                            break
                    if not swapped:
                        if len(cur_loras) < MAX_HELPER_LORAS:
                            cur_loras.append({
                                "lora": new_l,
                                "strength_model": m_str,
                                "strength_clip": c_str,
                                "enabled": True,
                                "role": role_desc
                            })
                        elif cur_loras:
                            for cand_idx in range(len(cur_loras) - 1, -1, -1):
                                if cur_loras[cand_idx].get("lora") not in pinned_lora_names and not cur_loras[cand_idx].get("lora", "").startswith(("Body_", "Body-")):
                                    cur_loras[cand_idx]["lora"] = new_l
                                    cur_loras[cand_idx]["strength_model"] = m_str
                                    cur_loras[cand_idx]["strength_clip"] = c_str
                                    cur_loras[cand_idx]["role"] = role_desc
                                    break

        # 2b. Apply Director Guidance Overrides (User Intent takes precedence)
        director_slots = extract_director_slots(effective_guidance, active_tier) if effective_guidance else []
        if effective_guidance or mutation_mode == "wild":
            intent = parse_guidance_intent(effective_guidance)
            if mutation_mode == "wild":
                intent["fresh"] = True
            exclude_pool = {l.get("lora") for sv in sets_dict.values() for l in sv.get("loras", [])} if intent["fresh"] else set()
            if intent.get("banned_loras"):
                exclude_pool.update(intent["banned_loras"])
            if banned_lora_names:
                exclude_pool.update(banned_lora_names)
            synth_log(f"GUIDANCE PARSED: categories={intent['categories']} fresh={intent['fresh']} slots={director_slots} "
                      f"banned={intent.get('banned_loras')} exclude_pool_size={len(exclude_pool)}")
            used_pool: set = set()
            effective_notes = effective_guidance if (effective_guidance and mutation_mode != "wild") else (f"{effective_guidance}\nfresh new stack".strip() if mutation_mode == "wild" else effective_guidance)
            for s_idx, (s_key, s_val) in enumerate(sets_dict.items()):
                s_val["loras"] = parse_and_apply_director_guidance(
                    effective_notes, tier_def, s_val.get("loras", []), s_key,
                    used_pool=used_pool, exclude_pool=exclude_pool, set_index=s_idx,
                    pinned_loras=pinned_lora_names)
        else:
            synth_log("GUIDANCE: none supplied - recipe changed only by validated model adjustments")

        for (_sk, _ln), (_m, _c) in pinned_snapshot.items():
            cur_set_loras = sets_dict.get(_sk, {}).get("loras", [])
            matched = False
            for _l in cur_set_loras:
                if _l.get("lora") == _ln:
                    _l["strength_model"], _l["strength_clip"] = _m, _c
                    matched = True
                    break
            if not matched and len(cur_set_loras) < MAX_HELPER_LORAS:
                cur_set_loras.append({"lora": _ln, "strength_model": _m, "strength_clip": _c, "enabled": True, "role": "pinned LoRA"})

        banned = [n for n, st in lora_pins.items() if st == "ban"]
        if banned:
            catalog_ = get_tagged_lora_catalog()
            for _sv in sets_dict.values():
                for _l in _sv.get("loras", []):
                    if _l.get("lora") in banned:
                        for _cat, _names in catalog_.items():
                            repl = next((n for n in _names if n not in banned and n != _l["lora"]), None)
                            if repl and _cat.lower() in _l["lora"].lower():
                                _l["lora"] = repl
                                break
        for _ln in inject_loras:
            for _sv in sets_dict.values():
                ls = _sv.get("loras", [])
                if ls and not any(x.get("lora") == _ln for x in ls):
                    ls[-1] = {"lora": _ln, "strength_model": 0.25, "strength_clip": 0.12,
                              "enabled": True, "role": "director-injected LoRA"}
        synth_log(f"CONTROLS: mode={mutation_mode} pins={lora_pins} inject={inject_loras} slots={target_slots_override}")

        # Enforce strict deduplication across all sets in tier_def and log exact recipe diffs
        for _sk, _sv in sets_dict.items():
            _sv["loras"] = deduplicate_lora_stack(_sv.get("loras", []))
            after_stack = [(l.get("lora"), l.get("strength_model")) for l in _sv["loras"]]
            synth_log(f"RECIPE {active_tier}/{_sk}: BEFORE {before_snapshot.get(_sk, [])}  ->  AFTER {after_stack}")

        rec_win = dossier.get("winning_set_recommendation")
        if rec_win in sets_dict:
            chosen_loras = sets_dict[rec_win].get("loras", [])
        else:
            chosen_loras = sets_dict.get("set_a", {}).get("loras", tier_def.get("loras", []))

        # 3. Mirror Unified Global Stack across T1-T5, Save Atomically & Broadcast to ComfyUI
        _sync_global_stack_across_tiers(base_recipe, chosen_loras)
        broadcast_status = _save_and_broadcast_unified_recipe(base_recipe)

        # 5. Flush & Archive Champions; Purge Rejected Renders
        set_synth_stage("Flushing Champions & Updating ComfyUI")
        archived_count, purged_count = flush_and_archive_champions()

        # 6. Auto-Queue next batch if requested (Targeted Evolution Sweep)
        queue_result = "Auto-queue disabled"
        if auto_queue:
            if target_slots_override:
                queue_slots = target_slots_override
                queue_reason = "ui-selected slots"
            elif director_slots:
                queue_slots = director_slots
                queue_reason = "director-specified"
            elif active_tier == "ALL":
                queue_slots = None
                queue_reason = "unified 5-tier parity sweep"
            else:
                conv_info = get_tier_convergence(tier=active_tier, target_per_slot=1, min_yield_pct=70.0, target_parity=0.70)
                missing_slots = conv_info.get("missing_slots", [])
                sub_slots = conv_info.get("sub_parity_slots", [])
                unsatisfied_slots = []
                for s in missing_slots + sub_slots:
                    if s not in unsatisfied_slots:
                        unsatisfied_slots.append(s)
                if unsatisfied_slots:
                    queue_slots = unsatisfied_slots
                    queue_reason = f"unsatisfied auto (missing={missing_slots}, sub-parity={sub_slots})"
                else:
                    queue_slots = None
                    queue_reason = "tier converged - sweeping full tier"

            synth_log(f"QUEUE: tier={active_tier} batch={batch_count} slots={queue_slots} ({queue_reason})")
            queue_result = trigger_comfy_auto_queue(
                batch_count=batch_count,
                updated_recipe=base_recipe,
                active_tier=active_tier,
                targeted_slots=queue_slots,
                workflow_mode=str(body.get("workflow_mode") or "standard"),
            )
            synth_log(f"QUEUE RESULT: {queue_result}")

        return {
            "status": "success",
            "message": f"Vision AI Synthesized ({dossier.get('model_used')})! Flushed {archived_count} champions, purged {purged_count} files.",
            "archived_count": archived_count,
            "purged_count": purged_count,
            "recipe_path": str(RECIPE_PATH),
            "comfy_broadcast": broadcast_status,
            "auto_queue_status": queue_result,
            "dossier": dossier,
            "guidance_applied": effective_guidance if effective_guidance else "None"
        }
    finally:
        set_synth_stage("Idle")


@app.post("/api/clear_workspace")
def clear_workspace(body: dict = Body(default={})):
    """Cleans up un-locked (or all if force=True) workspace renders and resets locks."""
    force = bool(body.get("force", False))
    conn = get_db()
    cur = conn.cursor()
    if force:
        cur.execute("DELETE FROM slot_locks")
    else:
        cur.execute("DELETE FROM slot_locks WHERE is_locked = 0")
    conn.commit()
    
    cur.execute("SELECT filename FROM slot_locks WHERE is_locked = 1")
    locked_filenames = {r[0] for r in cur.fetchall()}
    conn.close()

    purged = 0
    for p in WORKSPACE_DIR.glob("*.*"):
        if p.is_dir() or p.name.startswith("."):
            continue
        if force or p.name not in locked_filenames:
            try:
                p.unlink()
                purged += 1
            except Exception:
                pass

    if CROPS_DIR.exists():
        for cp in CROPS_DIR.glob("*.*"):
            if cp.is_dir() or cp.name.startswith("."):
                continue
            base_name = cp.name.replace("crop_", "")
            if force or base_name not in locked_filenames:
                try:
                    cp.unlink()
                    purged += 1
                except Exception:
                    pass

    return {
        "status": "success",
        "message": f"Workspace cleared. Purged {purged} files.",
        "purged_count": purged
    }


@app.post("/api/rerun_batch")
def rerun_batch(body: dict = Body(default={})):
    """Discards lingering un-locked renders and re-triggers a fresh ComfyUI batch."""
    batch_count = max(1, min(MAX_BATCH_PER_ROUND, int(body.get("batch_count", 15))))
    active_tier = body.get("active_tier", "T1")
    force_clear = bool(body.get("force_clear", True))
    raw_slots = body.get("targeted_slots") or body.get("target_slots")
    targeted_slots = None
    if raw_slots:
        if isinstance(raw_slots, list):
            targeted_slots = [int(s) for s in raw_slots if str(s).isdigit()]
        elif isinstance(raw_slots, (int, str)) and str(raw_slots).isdigit():
            targeted_slots = [int(raw_slots)]
        if targeted_slots:
            valid_tier_slots = set(TIER_SLOT_BLUEPRINTS.get(active_tier, {}).get("slots", []))
            if valid_tier_slots:
                targeted_slots = [s for s in targeted_slots if s in valid_tier_slots] or None

    # 1. Trigger ComfyUI queue FIRST so we never wipe workspace if ComfyUI is unreachable
    base_recipe = {}
    if RECIPE_PATH.exists():
        try:
            with open(RECIPE_PATH, "r", encoding="utf-8") as f:
                base_recipe = json.load(f)
        except Exception:
            pass

    queue_res = trigger_comfy_auto_queue(
        batch_count=batch_count,
        updated_recipe=base_recipe,
        active_tier=active_tier,
        targeted_slots=targeted_slots,
        workflow_mode=str(body.get("workflow_mode") or "standard"),
    )

    if not queue_res.startswith("Success:"):
        raise HTTPException(status_code=500, detail=queue_res)

    # 2. Clear workspace renders only if not targeting specific slots (or only clear un-locked of full sweep)
    if force_clear and not targeted_slots:
        clear_workspace({"force": True})

    slot_msg = f" for slot(s) {targeted_slots}" if targeted_slots else ""
    return {
        "status": "success",
        "message": f"Queued {batch_count} renders in {active_tier}{slot_msg}!",
        "queue_result": queue_res
    }


@app.post("/api/transmit_to_vespera")
def transmit_to_vespera(body: dict = Body(default={})):
    """Transmits active ranked batch, pore metrics, and director critiques directly to Vespera Neural Link."""
    guidance_notes = body.get("guidance_notes", "")
    effective_guidance = guidance_notes.strip()
    active_tier = norm_tier(body.get("active_tier", "T1"))
    batch_count = max(1, min(MAX_BATCH_PER_ROUND, int(body.get("batch_count", 15))))
    lora_pins = body.get("lora_pins", {}) or {}
    inject_loras = body.get("inject_loras", []) or []
    raw_target_slots = [int(s) for s in (body.get("target_slots") or []) if str(s).isdigit()]
    valid_tier_slots = set(TIER_SLOT_BLUEPRINTS.get(active_tier, {}).get("slots", []))
    target_slots_override = [s for s in raw_target_slots if not valid_tier_slots or s in valid_tier_slots]
    if raw_target_slots and not target_slots_override:
        synth_log(f"IGNORED OUT-OF-TIER SLOTS {raw_target_slots} for {active_tier} (valid={sorted(valid_tier_slots)})")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio,
               active_lora_stack, set_id, set_name, is_locked, rpg_tier, is_skipped, director_note
        FROM slot_locks
    """)
    rows = cur.fetchall()
    conn.close()
    locks_map = {r[2]: {"is_locked": bool(r[9]), "rpg_tier": r[10] or "B", "is_skipped": bool(r[11]), "director_note": r[12] or ""} for r in rows}

    if not RECIPE_PATH.exists():
        raise HTTPException(status_code=500, detail="Target recipe JSON not found on disk")

    with open(RECIPE_PATH, "r", encoding="utf-8") as f:
        base_recipe = json.load(f)

    tier_def = base_recipe.get("tiers", {}).get(active_tier, {})

    meta_files = list(WORKSPACE_DIR.glob(f"{active_tier}_Slot*.meta.json"))
    if not meta_files:
        all_metas = list(WORKSPACE_DIR.glob("*.meta.json"))
        # If requested tier has zero files on disk, auto-detect active tier present in workspace
        present_tiers = []
        for mf in all_metas:
            try:
                tk = norm_tier(json.loads(mf.read_text(encoding="utf-8")).get("tier", ""))
                if tk and tk not in present_tiers:
                    present_tiers.append(tk)
            except Exception:
                pass
        if active_tier not in present_tiers and len(present_tiers) == 1:
            active_tier = present_tiers[0]
            tier_def = base_recipe.get("tiers", {}).get(active_tier, {})
        meta_files = all_metas

    all_workspace_items = []
    locked_items = []
    card_critiques = []
    for mf in meta_files:
        try:
            m_data = json.loads(mf.read_text(encoding="utf-8"))
            m_fname = m_data.get("filename", mf.stem + ".png")
            t_key = norm_tier(m_data.get("tier", "T1"))
            if t_key != active_tier:
                continue

            lk_info = locks_map.get(m_fname, {})
            if lk_info.get("is_skipped"):
                continue
            r_tier = (m_data.get("rpg_tier") or lk_info.get("rpg_tier") or "B").upper()
            is_locked = lk_info.get("is_locked", False)
            dnote = (m_data.get("director_note") or lk_info.get("director_note") or "").strip()
            if dnote:
                card_critiques.append(f"Slot #{m_data.get('slot_id')} ({r_tier}): {dnote}")

            crop_fn = m_data.get("crop_filename", f"crop_{m_fname}")
            crop_abs = str(CROPS_DIR / crop_fn)
            full_abs = str(WORKSPACE_DIR / m_fname)

            item_obj = {
                "slot_id": int(m_data.get("slot_id", 0)),
                "tier": t_key,
                "filename": m_fname,
                "crop_filename": crop_fn,
                "crop_path": crop_abs,
                "full_path": full_abs,
                "dermal_pore_score": float(m_data.get("dermal_pore_score", 0.0)),
                "rg_color_ratio": float(m_data.get("rg_color_ratio", 1.0)),
                "active_lora_stack": m_data.get("active_lora_stack", []),
                "set_id": m_data.get("set_id", "default"),
                "set_name": m_data.get("set_name", "Primary Recipe"),
                "is_locked": is_locked,
                "rpg_tier": r_tier,
                "director_note": dnote
            }
            all_workspace_items.append(item_obj)
            if is_locked:
                locked_items.append(item_obj)
        except Exception:
            pass

    guidance_sections = []
    if effective_guidance:
        guidance_sections.append(effective_guidance)
    if card_critiques:
        guidance_sections.append("DIRECTOR CARD CRITIQUES:\n" + "\n".join(card_critiques))
    full_guidance = "\n\n".join(guidance_sections).strip()

    top_candidates = [it for it in all_workspace_items if it["rpg_tier"] in ["S", "A"] or it["is_locked"]]
    bottom_candidates = [it for it in all_workspace_items if it["rpg_tier"] in ["C", "F"] or (it.get("director_note") and not it.get("is_locked"))]

    payload_obj = {
        "tier": active_tier,
        "batch_count": batch_count,
        "director_notes": full_guidance,
        "lora_pins": lora_pins,
        "inject_loras": inject_loras,
        "targeted_slots": target_slots_override,
        "current_tier_recipe": tier_def,
        "top_candidates": top_candidates,
        "bottom_candidates": bottom_candidates,
        "locked_items": locked_items,
        "all_items": all_workspace_items,
        "item_count": len(all_workspace_items)
    }

    bridge_json_path = BASE_DIR / "data" / "latest_vespera_bridge_request.json"
    with open(bridge_json_path, "w", encoding="utf-8") as f:
        json.dump(payload_obj, f, indent=2)

    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO curation_bridge_requests (tier, batch_count, director_notes, payload, status)
        VALUES (?, ?, ?, ?, 'pending')
    """, (active_tier, batch_count, full_guidance, json.dumps(payload_obj)))
    req_id = cur.lastrowid
    conn.commit()
    conn.close()

    return {
        "status": "success",
        "message": "⚡ Transmitted to Vespera Neural Link! Switch to chat for interactive debrief & synthesis.",
        "request_id": req_id,
        "item_count": len(all_workspace_items),
        "top_count": len(top_candidates),
        "bottom_count": len(bottom_candidates),
        "locked_count": len(locked_items)
    }


@app.get("/api/vespera_bridge_status")
def get_vespera_bridge_status():
    """Returns the latest Vespera bridge request status and synthesis response."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, created_at, tier, batch_count, status, synthesis_response
        FROM curation_bridge_requests ORDER BY id DESC LIMIT 1
    """)
    row = cur.fetchone()
    conn.close()
    if not row:
        return {"status": "none", "message": "No active bridge requests."}

    req_id, created_at, tier, b_count, st, synth_resp = row
    resp_obj = {}
    if synth_resp:
        try:
            resp_obj = json.loads(synth_resp)
        except Exception:
            resp_obj = {"raw": synth_resp}

    return {
        "status": st,
        "request_id": req_id,
        "created_at": created_at,
        "tier": tier,
        "batch_count": b_count,
        "synthesis": resp_obj
    }


@app.get("/api/synthesis_dossier")
def get_synthesis_dossier():
    """Serves the latest multimodal vision synthesis dossier."""
    if DOSSIER_PATH.exists():
        try:
            with open(DOSSIER_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"message": "No synthesis dossier recorded yet. Click '🏆 Synthesize, Flush & Queue Next' to generate your first multimodal evaluation."}


@app.get("/api/synthesis_log")
def get_synthesis_log(lines: int = 120):
    """Serves the recent tail of data/synthesis.log for auditing."""
    log_p = BASE_DIR / "data" / "synthesis.log"
    if not log_p.exists():
        return {"lines": []}
    try:
        all_lines = log_p.read_text(encoding="utf-8", errors="replace").splitlines()
        return {"path": str(log_p), "lines": all_lines[-max(1, min(1000, lines)):]}
    except Exception as e:
        return {"error": str(e), "lines": []}


@app.get("/api/golden_vault")
def get_golden_vault():
    """Lists all archived champions organized by tier with parity scores."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, 
               training_caption, set_name, vault_path, flushed_at, composite_parity_score, rpg_tier, director_note 
        FROM golden_champions ORDER BY flushed_at DESC
    """)
    rows = cur.fetchall()
    conn.close()

    vault_data = {"T1": [], "T2": [], "T3": [], "T4": [], "T5": []}
    for r in rows:
        t = r[1]
        vault_data.setdefault(t, []).append({
            "slot_id": r[0],
            "tier": r[1],
            "filename": r[2],
            "crop_filename": r[3],
            "dermal_pore_score": r[4],
            "rg_color_ratio": r[5],
            "training_caption": r[6],
            "set_name": r[7],
            "vault_path": r[8],
            "flushed_at": r[9],
            "parity_score": float(r[10] or 0.0),
            "rpg_tier": r[11] or "S",
            "director_note": r[12] or ""
        })
    return vault_data


@app.post("/api/unvault")
def unvault_champions(body: dict = Body(default={})):
    """Removes champions from Golden Vault and ai-toolkit dataset:
    - filename: specific image filename (e.g. 'T1_Slot00_s10.png')
    - tier: 'T1'..'T5' (removes all champions in that tier)
    - all: True (purges the entire vault across all tiers)
    """
    target_fname = body.get("filename", "").strip()
    target_tier = body.get("tier", "").strip().upper()
    unvault_all = bool(body.get("all", False))

    if not target_fname and not target_tier and not unvault_all:
        raise HTTPException(status_code=400, detail="Must specify filename, tier, or all=True")

    conn = get_db()
    cur = conn.cursor()

    if target_fname:
        cur.execute("SELECT slot_id, tier, filename, crop_filename FROM golden_champions WHERE filename = ?", (target_fname,))
        targets = cur.fetchall()
    elif target_tier:
        cur.execute("SELECT slot_id, tier, filename, crop_filename FROM golden_champions WHERE tier = ?", (target_tier,))
        targets = cur.fetchall()
    else:  # unvault_all
        cur.execute("SELECT slot_id, tier, filename, crop_filename FROM golden_champions")
        targets = cur.fetchall()

    if not targets:
        conn.close()
        return {"status": "success", "message": "No matching champions found to unvault", "removed_count": 0}

    deleted_fnames = [r[2] for r in targets]
    cur.executemany("DELETE FROM golden_champions WHERE filename = ?", [(fn,) for fn in deleted_fnames])
    conn.commit()
    conn.close()

    removed_files = 0
    for sid, t_key, fname, crop_fname in targets:
        stem = Path(fname).stem
        vault_t = GOLDEN_ANCHOR_DIR / t_key
        export_t = DATASET_EXPORT_DIR / t_key

        paths_to_delete = [
            vault_t / fname,
            vault_t / f"{stem}.meta.json",
            vault_t / f"{stem}.txt",
            vault_t / "crops" / crop_fname,
            vault_t / "crops" / f"crop_{fname}",
            export_t / fname,
            export_t / f"{stem}.txt",
        ]
        for p in paths_to_delete:
            if p.exists():
                try:
                    p.unlink()
                    removed_files += 1
                except Exception:
                    pass

    target_desc = f"image '{target_fname}'" if target_fname else (f"Tier {target_tier}" if target_tier else "entire vault")
    synth_log(f"UNVAULT: removed {len(targets)} champions ({removed_files} files) for {target_desc}")

    return {
        "status": "success",
        "message": f"Successfully unvaulted {len(targets)} champion(s) from {target_desc}.",
        "removed_champions": len(targets),
        "removed_files": removed_files,
        "filenames": deleted_fnames
    }


# ==============================================================================
# TIER CONVERGENCE & STOPPING CRITERIA BLUEPRINTS
# ==============================================================================
TIER_SLOT_BLUEPRINTS = {
    "T1": {"slots": list(range(0, 15)), "name": "🎯 Tier 1: Identity Anchors", "total_slots": 15},
    "T2": {"slots": list(range(15, 25)), "name": "🔥 Tier 2: Raw Anatomy & Boudoir", "total_slots": 10},
    "T3": {"slots": list(range(25, 40)), "name": "👗 Tier 3: Wardrobe Agnosticism", "total_slots": 15},
    "T4": {"slots": list(range(40, 50)), "name": "🌐 Tier 4: 3D Spatial Awareness", "total_slots": 10},
    "T5": {"slots": list(range(50, 65)), "name": "📸 Tier 5: Candid Lifestyle", "total_slots": 15}
}


@app.get("/api/tier_convergence")
def get_tier_convergence(
    tier: str = "T1",
    target_per_slot: int = 1,
    min_yield_pct: float = 70.0,
    target_parity: float = 0.70
):
    """Calculates whether the active tier meets the Dual-Gate RPG Convergence Condition."""
    # Unpack FastAPI Query objects if passed as default directly in Python code
    if hasattr(target_per_slot, 'default'):
        target_per_slot = int(target_per_slot.default)
    else:
        target_per_slot = int(target_per_slot)

    if hasattr(min_yield_pct, 'default'):
        min_yield_pct = float(min_yield_pct.default)
    else:
        min_yield_pct = float(min_yield_pct)

    if hasattr(target_parity, 'default'):
        target_parity = float(target_parity.default)
    else:
        target_parity = float(target_parity)

    if hasattr(tier, 'default'):
        tier = str(tier.default)
    else:
        tier = str(tier)

    t_key = norm_tier(tier)
    blueprint = TIER_SLOT_BLUEPRINTS.get(t_key, TIER_SLOT_BLUEPRINTS["T1"])
    expected_slots = blueprint["slots"]

    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT slot_id, composite_parity_score, dermal_pore_score, rg_color_ratio 
        FROM golden_champions WHERE tier = ?
    """, (t_key,))
    gc_rows = cur.fetchall()

    cur.execute("""
        SELECT slot_id, composite_parity_score, dermal_pore_score, rg_color_ratio
        FROM slot_locks WHERE tier = ? AND is_locked = 1
    """, (t_key,))
    sl_rows = cur.fetchall()
    conn.close()

    latest_dossier = {}
    if DOSSIER_PATH.exists():
        try:
            latest_dossier = json.loads(DOSSIER_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    v_scores = latest_dossier.get("biometric_scores", {})
    comp_score = float(latest_dossier.get("director_compliance_score", 85.0))

    # Build slot parity map
    slot_parities = {sid: [] for sid in expected_slots}
    for row in gc_rows + sl_rows:
        sid, comp_p, pore_s, rg_r = row
        if sid in slot_parities:
            if comp_p and float(comp_p) > 0.0:
                p_val = float(comp_p)
            else:
                p_val = calculate_composite_parity_score(v_scores, pore_s, rg_r, comp_score)
            slot_parities[sid].append(p_val)

    covered_slots = [sid for sid in expected_slots if len(slot_parities[sid]) >= target_per_slot]
    missing_slots = [sid for sid in expected_slots if len(slot_parities[sid]) < target_per_slot]
    coverage_pct = round((len(covered_slots) / len(expected_slots)) * 100, 1)

    all_best_parities = [max(slot_parities[sid]) for sid in covered_slots]
    mean_tier_parity = round(sum(all_best_parities) / len(all_best_parities), 3) if all_best_parities else 0.0
    min_slot_parity = round(min(all_best_parities), 3) if all_best_parities else 0.0

    # Sub-parity slots are slots that HAVE candidates, but whose best parity is below target
    sub_parity_slots = [sid for sid in covered_slots if max(slot_parities[sid]) < target_parity]
    best_slot_parities = {sid: round(max(slot_parities[sid]), 3) if slot_parities[sid] else 0.0 for sid in expected_slots}

    meta_files = list(WORKSPACE_DIR.glob(f"{t_key}_Slot*.meta.json"))
    total_workspace = len(meta_files)
    locked_count = len(sl_rows)
    last_batch_yield = round((locked_count / total_workspace * 100), 1) if total_workspace > 0 else 0.0

    # DUAL-GATE CONVERGENCE:
    # Gate 1: 100% of slots covered
    # Gate 2: Mean tier parity >= target_parity (>= 0.70) AND min_slot_parity >= 0.60
    is_converged = bool(
        len(missing_slots) == 0 and 
        len(covered_slots) == len(expected_slots) and 
        mean_tier_parity >= target_parity and 
        min_slot_parity >= 0.60
    )

    evolved_version = 1
    if EVOLVED_CHAR_PATH.exists():
        try:
            char_d = json.loads(EVOLVED_CHAR_PATH.read_text(encoding="utf-8"))
            evolved_version = char_d.get("evolution_version", 1)
        except Exception:
            pass

    result = {
        "tier": t_key,
        "tier_name": blueprint["name"],
        "total_slots": len(expected_slots),
        "covered_slots_count": len(covered_slots),
        "covered_slots": covered_slots,
        "missing_slots": missing_slots,
        "sub_parity_slots": sub_parity_slots,
        "best_slot_parities": best_slot_parities,
        "slot_coverage_pct": coverage_pct,
        "target_per_slot": target_per_slot,
        "target_parity": target_parity,
        "mean_tier_parity": mean_tier_parity,
        "min_slot_parity": min_slot_parity,
        "min_yield_pct": min_yield_pct,
        "last_batch_yield_pct": last_batch_yield,
        "is_converged": is_converged,
        "evolution_version": evolved_version,
        "golden_recipe": latest_dossier.get("slider_adjustments", []),
        "winning_set": latest_dossier.get("winning_set_recommendation", "set_c")
    }
    if t_key == "T5":
        seen = set()
        sources = list(WORKSPACE_DIR.glob("T5_Slot*.meta.json")) + list((GOLDEN_ANCHOR_DIR / "T5").glob("T5_Slot*.meta.json"))
        for mf in sources:
            try:
                pi = json.loads(mf.read_text(encoding="utf-8")).get("pose_index")
                if pi is not None and str(pi).isdigit():
                    seen.add(int(pi))
            except Exception:
                pass
        by_block = {b: sum(1 for p in seen if p // 15 == b) for b in range(10)}
        result["t5_pose_coverage"] = {
            "seen": len(seen),
            "total": 150,
            "pct": round(len(seen) / 150 * 100, 1),
            "by_block": by_block,
            "blocks": by_block,
        }
    return result


def _propagate_t2_master_core(base_recipe: dict) -> dict:
    """Forward T2 Master Core Propagation (4-LoRA Hard Cap):
    Branches T2's calibrated facial/dermal core (Age, Skin, Realism/Detailer)
    forward to T3, T4, and T5, preserving 1 tier-specific slot
    and enforcing MAX_HELPER_LORAS = 4 per set."""
    tiers = base_recipe.get("tiers", {})
    t2_cfg = tiers.get("T2", {})
    t2_act = t2_cfg.get("active_set", "set_a")
    t2_loras = t2_cfg.get("loras") or t2_cfg.get("sets", {}).get(t2_act, {}).get("loras", [])
    if not t2_loras:
        return {"updated_tiers": [], "core_loras": []}

    def _is_core_lora(lname: str) -> bool:
        return lname == "Body-Age_Slider.safetensors" or lname.startswith(
            ("Skin-", "Skin_", "Realism-", "Realism_", "Detailer-", "Detailer_")
        )

    # Core = facial maturity (Body-Age_Slider) + dermis (Skin-*) + realism/detailer (capped at 3 core slots)
    core_entries = []
    for l in t2_loras:
        lname = l.get("lora", "")
        if not lname or not l.get("enabled", True):
            continue
        if _is_core_lora(lname):
            core_entries.append(copy.deepcopy(l))
    core_entries = core_entries[: max(1, MAX_HELPER_LORAS - 1)]

    updated_tiers = []
    for target_t in ("T3", "T4", "T5"):
        t_cfg = tiers.get(target_t)
        if not t_cfg:
            continue
        for s_val in t_cfg.get("sets", {}).values():
            existing = s_val.get("loras", [])
            # Keep tier-specific non-core LoRAs (e.g. Body-Skinny_Voluptuous_Slider, Lighting-*)
            tier_specific = [
                copy.deepcopy(x) for x in existing
                if x.get("lora") and not _is_core_lora(x.get("lora", ""))
            ]
            synced_core = []
            for c in core_entries:
                c_copy = copy.deepcopy(c)
                src_m = float(c_copy.get("strength_model", 0.0))
                if target_t == "T1" and c_copy["lora"].startswith(("Detailer-", "Detailer_")):
                    src_m = min(src_m, 0.18)
                c_copy["strength_model"] = round(src_m, 2)
                c_copy["strength_clip"] = round(src_m * 0.5, 2)
                synced_core.append(c_copy)
            # Combine: tier-specific anchors + synced T2 core, hard-capped at MAX_HELPER_LORAS (4)
            free_slots = max(0, MAX_HELPER_LORAS - len(synced_core))
            s_val["loras"] = deduplicate_lora_stack(tier_specific[:free_slots] + synced_core, MAX_HELPER_LORAS)
        act_s = t_cfg.get("active_set", "set_a")
        if act_s in t_cfg.get("sets", {}):
            t_cfg["loras"] = copy.deepcopy(t_cfg["sets"][act_s].get("loras", []))
        updated_tiers.append(target_t)

    return {"updated_tiers": updated_tiers, "core_loras": sorted(c["lora"] for c in core_entries)}


@app.post("/api/sync_t2_core")
def sync_t2_core():
    """Mirrors the Unified Global Stack identically across T1-T5 and syncs all recipe copies."""
    if not RECIPE_PATH.exists():
        raise HTTPException(status_code=404, detail="Recipe JSON not found")
    base_recipe = json.loads(RECIPE_PATH.read_text(encoding="utf-8"))
    seed_stack = base_recipe.get("global_stack") or (base_recipe.get("tiers", {}).get("T1", {}).get("loras") or [])
    _sync_global_stack_across_tiers(base_recipe, seed_stack)
    broadcast_status = _save_and_broadcast_unified_recipe(base_recipe)
    return {
        "status": "success",
        "updated_tiers": ["T1", "T2", "T3", "T4", "T5"],
        "core_loras": [x.get("lora") for x in base_recipe.get("global_stack", [])],
        "comfy_broadcast": broadcast_status,
        "message": f"Synced Unified Global Stack ({len(base_recipe.get('global_stack', []))} LoRAs) across T1–T5."
    }


@app.post("/api/advance_tier")
def advance_tier(body: dict = Body(default={})):
    """Advances workflow to next tier, flushes champions, saves final golden_recipe.json in vault,
    inherits winning recipe into next tier baseline, updates evolved character sheet, and broadcasts to ComfyUI."""
    current_tier = body.get("current_tier", "T1")
    next_tier = body.get("next_tier", "T2")
    body_notes = body.get("body_evolution_notes", "").strip()
    update_baseline = body.get("update_baseline", True)
    dry_run = body.get("dry_run", False)

    # 1. Flush & Archive Champions for current_tier; Purge rejected renders
    archived_count, purged_count = (0, 0)
    if not dry_run:
        archived_count, purged_count = flush_and_archive_champions()

    # 2. Archive golden_recipe.json in vault for current_tier
    vault_tier_dir = GOLDEN_ANCHOR_DIR / current_tier
    vault_tier_dir.mkdir(parents=True, exist_ok=True)
    recipe_archive_path = vault_tier_dir / "golden_recipe.json"

    latest_dossier = {}
    if DOSSIER_PATH.exists():
        try:
            latest_dossier = json.loads(DOSSIER_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass

    base_recipe = {}
    if RECIPE_PATH.exists():
        try:
            base_recipe = json.loads(RECIPE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass

    curr_tier_cfg = base_recipe.get("tiers", {}).get(current_tier, {})
    winning_set_id = curr_tier_cfg.get("active_set", latest_dossier.get("winning_set_recommendation", "set_a"))
    winning_loras = curr_tier_cfg.get("loras", [])
    if not winning_loras and winning_set_id in curr_tier_cfg.get("sets", {}):
        winning_loras = curr_tier_cfg["sets"][winning_set_id].get("loras", [])

    golden_payload = {
        "tier": current_tier,
        "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "winning_set": winning_set_id,
        "calibrated_loras": winning_loras,
        "calibrated_sliders": latest_dossier.get("slider_adjustments", []),
        "biometric_scorecard": latest_dossier.get("biometric_scores", {}),
        "body_evolution_notes": body_notes
    }

    if not dry_run:
        recipe_archive_path.write_text(json.dumps(golden_payload, indent=2), encoding="utf-8")

    # 3. Inherit winning LoRA stack along linear progression: T1 -> T2 -> T3 -> T4 -> T5
    if not dry_run and next_tier in base_recipe.get("tiers", {}):
        next_tier_cfg = base_recipe["tiers"][next_tier]
        base_source_loras = winning_loras

        def _seed_tier_from_base(target_cfg: dict, src_loras: list, cap_t1_detailer: bool = False) -> None:
            seeded = []
            for l in src_loras:
                if not l.get("lora") or not l.get("enabled", True):
                    continue
                item = copy.deepcopy(l)
                if cap_t1_detailer and item["lora"].startswith(("Detailer-", "Detailer_")):
                    sm = min(float(item.get("strength_model", 0.0)), 0.18)
                    item["strength_model"] = round(sm, 2)
                    item["strength_clip"] = round(sm * 0.5, 2)
                seeded.append(item)
            seeded = deduplicate_lora_stack(seeded, MAX_HELPER_LORAS)
            if not seeded:
                return
            cat = get_tagged_lora_catalog()
            alt_pool = [
                n for c in ("Realism", "Photo", "Detailer", "Skin")
                for n in cat.get(c, [])
                if n != "Detailer-Smoky_Eyeliner.safetensors"
            ]
            used_alts = {l.get("lora") for l in seeded}
            set_items = list(target_cfg.get("sets", {}).items())
            for s_idx, (s_key, s_val) in enumerate(set_items):
                variant = copy.deepcopy(seeded)
                if s_idx > 0:
                    cand = next((n for n in alt_pool if n not in used_alts), None)
                    if cand and len(variant) < MAX_HELPER_LORAS:
                        sm = 0.18 if cand.startswith("Detailer-") else 0.25
                        variant.append({"lora": cand, "strength_model": sm, "strength_clip": round(sm * 0.5, 2),
                                        "enabled": True, "role": f"initial {s_key} exploration variant"})
                        used_alts.add(cand)
                    elif cand:
                        for vi in range(len(variant) - 1, -1, -1):
                            ln = variant[vi].get("lora", "")
                            if not ln.startswith(("Body_", "Body-", "Skin-AntiPlastic")):
                                sm = 0.18 if cand.startswith("Detailer-") else 0.28
                                variant[vi] = {"lora": cand, "strength_model": sm, "strength_clip": round(sm * 0.5, 2),
                                               "enabled": True, "role": f"initial {s_key} exploration variant"}
                                used_alts.add(cand)
                                break
                s_val["loras"] = deduplicate_lora_stack(variant, MAX_HELPER_LORAS)
            n_act_set = target_cfg.get("active_set", "set_a")
            if n_act_set in target_cfg.get("sets", {}):
                target_cfg["loras"] = copy.deepcopy(target_cfg["sets"][n_act_set].get("loras", []))
            else:
                target_cfg["loras"] = copy.deepcopy(seeded)

        _seed_tier_from_base(next_tier_cfg, base_source_loras, cap_t1_detailer=(next_tier == "T1"))

        # Hub-and-Spoke: when advancing from T2, also sync T2 core forward to T3-T5
        if current_tier == "T2":
            _propagate_t2_master_core(base_recipe)

        temp_path = RECIPE_PATH.with_suffix(".tmp")
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(base_recipe, f, indent=2)
        temp_path.replace(RECIPE_PATH)
        comfy_recipe_copy = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data\tier_lora_recipes_phase1.json")
        if comfy_recipe_copy.parent.exists():
            try:
                shutil.copy2(RECIPE_PATH, comfy_recipe_copy)
            except Exception:
                pass

    # 4. Evolve Dynamic Character Sheet (vespera_evolved.json)
    if not dry_run and update_baseline:
        char_sheet = {}
        if EVOLVED_CHAR_PATH.exists():
            try:
                char_sheet = json.loads(EVOLVED_CHAR_PATH.read_text(encoding="utf-8"))
            except Exception:
                pass
        if not char_sheet and BASE_CHAR_PATH.exists():
            try:
                char_sheet = json.loads(BASE_CHAR_PATH.read_text(encoding="utf-8"))
            except Exception:
                pass

        char_sheet["evolution_version"] = char_sheet.get("evolution_version", 1) + 1
        char_sheet["last_updated_tier"] = next_tier
        if body_notes:
            if "body_evolution_notes" not in char_sheet:
                char_sheet["body_evolution_notes"] = []
            char_sheet["body_evolution_notes"].append({
                "tier_transition": f"{current_tier}->{next_tier}",
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "notes": body_notes
            })
            if body_notes not in char_sheet.setdefault("active_aesthetic_directives", []):
                char_sheet["active_aesthetic_directives"].append(body_notes)

        try:
            with open(EVOLVED_CHAR_PATH, "w", encoding="utf-8") as f:
                json.dump(char_sheet, f, indent=2)
            comfy_char_copy = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data\characters\vespera_evolved.json")
            if comfy_char_copy.parent.exists():
                shutil.copy2(EVOLVED_CHAR_PATH, comfy_char_copy)
        except Exception:
            pass

    # 5. Broadcast live cache eviction to ComfyUI
    broadcast_status = "Skipped (ComfyUI offline)"
    try:
        req = urllib.request.Request(
            f"{COMFY_URL}/vespera/tier_recipes/revert",
            data=json.dumps({"phase": "Phase 1"}).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            if resp.status == 200:
                broadcast_status = "Success: ComfyUI LoRA Loader Reloaded Live!"
    except Exception as e:
        broadcast_status = f"Offline / Manual Revert Required ({e})"

    next_mode_name = "450-Image Tier Sweeps" if next_tier == "COMPLETE" else TIER_SLOT_BLUEPRINTS.get(next_tier, {}).get("name", next_tier)
    success_msg = (
        f"Successfully locked Tier 5 golden recipe ({archived_count} champions archived). All 5 tiers calibrated! Workstation is primed for the 450-image Tier Sweeps."
        if next_tier == "COMPLETE" else
        f"Successfully locked {current_tier} golden recipe ({archived_count} champions archived), synchronized baseline into {next_tier}, and primed sequencer."
    )

    return {
        "status": "success",
        "current_tier": current_tier,
        "next_tier": next_tier,
        "archived_champions": archived_count,
        "purged_renders": purged_count,
        "vault_recipe_path": str(recipe_archive_path),
        "comfy_broadcast": broadcast_status,
        "next_tier_mode": next_mode_name,
        "message": success_msg
    }


@app.get("/api/hud")
def get_hud():
    """Live telemetry for ComfyUI queue, Ollama vision model health, and RTX 4070 VRAM."""
    comfy_info = {"running": 0, "pending": 0, "online": False}
    try:
        req = urllib.request.Request(f"{COMFY_URL}/queue")
        with urllib.request.urlopen(req, timeout=1.0) as resp:
            qdata = json.loads(resp.read().decode("utf-8"))
            comfy_info = {
                "running": len(qdata.get("queue_running", [])),
                "pending": len(qdata.get("queue_pending", [])),
                "online": True,
            }
    except Exception:
        pass

    now = time.time()

    # Cache Ollama tags lookup for 4 seconds
    if now - _HUD_TELEMETRY_CACHE["ollama_time"] > 4.0:
        ollama_online = False
        vision_model = FALLBACK_VISION_MODEL
        try:
            req = urllib.request.Request(f"{OLLAMA_URL}/api/tags")
            with urllib.request.urlopen(req, timeout=1.0) as resp:
                if resp.status == 200:
                    ollama_online = True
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
        _HUD_TELEMETRY_CACHE["ollama_info"] = {"online": ollama_online, "vision_model": vision_model}
        _HUD_TELEMETRY_CACHE["ollama_time"] = now

    ollama_info = _HUD_TELEMETRY_CACHE["ollama_info"]

    # Cache nvidia-smi VRAM check for 3 seconds to avoid subprocess latency spikes
    if now - _HUD_TELEMETRY_CACHE["vram_time"] > 3.0:
        try:
            res = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=1.5
            )
            if res.returncode == 0 and res.stdout.strip():
                parts = [int(p.strip()) for p in res.stdout.strip().splitlines()[0].split(",")]
                if len(parts) >= 2 and parts[1] > 0:
                    used, total = parts[0], parts[1]
                    _HUD_TELEMETRY_CACHE["vram_info"] = {"used_mb": used, "total_mb": total, "pct": round((used / total) * 100)}
                    _HUD_TELEMETRY_CACHE["vram_time"] = now
        except Exception:
            pass

    vram_info = _HUD_TELEMETRY_CACHE["vram_info"]

    last_synth = None
    dossier_path = BASE_DIR / "data" / "latest_synthesis_dossier.json"
    if dossier_path.exists():
        try:
            d_data = json.loads(dossier_path.read_text(encoding="utf-8", errors="ignore"))
            mtime = dossier_path.stat().st_mtime
            t_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
            last_synth = {
                "target_tier": d_data.get("active_tier") or "T1",
                "winning_set": d_data.get("winning_set_recommendation") or "set_a",
                "timestamp": t_str,
                "compliance_score": d_data.get("director_compliance_score", 0),
            }
        except Exception:
            pass

    return {
        "comfy": comfy_info,
        "ollama": ollama_info,
        "vram": vram_info,
        "comfy_online": comfy_info["online"],
        "queue_running": comfy_info["running"],
        "queue_pending": comfy_info["pending"],
        "vram_used_gb": round(vram_info["used_mb"] / 1024, 2),
        "vram_total_gb": round(vram_info["total_mb"] / 1024, 1) if vram_info["total_mb"] else 12.0,
        "last_synth": last_synth,
        "synth_status": _SYNTH_STATE,
        "synth_stage": _SYNTH_STATE["stage"],
        "synth_running": _SYNTH_STATE["running"],
        "reasoning_models": ["hermes3:8b", "deepseek-r1-abliterated:qwen8b"],
        "default_reasoning_model": os.environ.get("VESPERA_SYNTH_MODEL", "hermes3:8b"),
    }


@app.get("/api/recipe_telemetry")
def get_recipe_telemetry():
    """Serves the current tier LoRA recipe JSON and available LoRA safetensor filenames."""
    recipe = {}
    if RECIPE_PATH.exists():
        try:
            recipe = json.loads(RECIPE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    available = sorted([f.name for f in COMFY_LORAS_DIR.glob("*.safetensors")]) if COMFY_LORAS_DIR.exists() else []
    return {"recipes": recipe, "recipe": recipe, "available_loras": available, "path": str(RECIPE_PATH)}


@app.post("/api/save_global_stack")
def save_global_stack(body: dict = Body(...)):
    """Save one Unified Global Stack, mirror identically across T1-T5, sync 8886/ComfyUI, and reload live."""
    loras = body.get("loras")
    if not isinstance(loras, list):
        raise HTTPException(status_code=400, detail="Expected 'loras' list in request body.")
    base_recipe = json.loads(RECIPE_PATH.read_text(encoding="utf-8")) if RECIPE_PATH.exists() else {"tiers": {}}
    _sync_global_stack_across_tiers(base_recipe, loras)
    broadcast_status = _save_and_broadcast_unified_recipe(base_recipe)
    return {
        "status": "ok",
        "global_stack": base_recipe["global_stack"],
        "recipe": base_recipe,
        "comfy_broadcast": broadcast_status,
        "message": f"Saved Unified Global Stack ({len(base_recipe['global_stack'])} LoRAs) across T1–T5! ({broadcast_status})",
    }


@app.post("/api/queue_parity_test")
def queue_parity_test(body: dict = Body(default={})):
    """Queue 1-3 representative slots per tier, or half of each tier (T1:7, T2:5, T3:7, T4:5, T5:7 = 31)."""
    mode = str(body.get("mode") or "").strip().lower()
    workflow_mode = str(body.get("workflow_mode") or "standard").strip().lower()
    if mode == "half_tiers":
        slots = [
            0, 2, 4, 7, 9, 11, 14,
            15, 17, 19, 21, 24,
            25, 27, 29, 32, 34, 36, 39,
            40, 42, 44, 46, 49,
            50, 52, 54, 57, 59, 61, 64,
        ]
    else:
        per_tier = max(1, min(3, int(body.get("per_tier", 2))))
        rep_slots_by_tier = {
            "T1": [0, 2, 5],
            "T2": [15, 17, 20],
            "T3": [25, 27, 30],
            "T4": [40, 42, 45],
            "T5": [50, 52, 55],
        }
        slots = []
        for t in ("T1", "T2", "T3", "T4", "T5"):
            slots.extend(rep_slots_by_tier[t][:per_tier])

    base_recipe = json.loads(RECIPE_PATH.read_text(encoding="utf-8")) if RECIPE_PATH.exists() else {}
    if base_recipe.get("global_stack"):
        _sync_global_stack_across_tiers(base_recipe, base_recipe["global_stack"])

    queue_res = trigger_comfy_auto_queue(
        batch_count=len(slots),
        updated_recipe=base_recipe,
        active_tier="ALL",
        targeted_slots=slots,
        workflow_mode=workflow_mode,
    )
    if not queue_res.startswith("Success:"):
        raise HTTPException(status_code=502, detail=queue_res)
    label = "Half-Tier Sweep (T1:7, T2:5, T3:7, T4:5, T5:7)" if mode == "half_tiers" else "cross-tier parity renders"
    return {
        "status": "queued",
        "queued": len(slots),
        "jobs": slots,
        "queue_result": queue_res,
        "message": f"Queued {len(slots)} {label} across T1–T5!",
    }


@app.post("/api/recipe_save")
def save_recipe_telemetry(body: dict = Body(default={})):
    """Snapshots a timestamped backup, atomically saves the unified recipe JSON, and broadcasts reload to ComfyUI."""
    recipe = body.get("recipe")
    if not isinstance(recipe, dict) or "tiers" not in recipe:
        if RECIPE_PATH.exists():
            recipe = json.loads(RECIPE_PATH.read_text(encoding="utf-8"))
        else:
            raise HTTPException(status_code=400, detail="Invalid recipe payload")

    if isinstance(recipe.get("global_stack"), list):
        _sync_global_stack_across_tiers(recipe, recipe["global_stack"])
    else:
        for t_val in recipe.get("tiers", {}).values():
            for s_val in t_val.get("sets", {}).values():
                s_val["loras"] = deduplicate_lora_stack(s_val.get("loras", []), MAX_HELPER_LORAS)
            if "loras" in t_val and isinstance(t_val["loras"], list):
                t_val["loras"] = deduplicate_lora_stack(t_val["loras"], MAX_HELPER_LORAS)

    snap_dir = BASE_DIR / "data" / "recipe_snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    snap_path = snap_dir / f"recipe_snapshot_{time.strftime('%Y%m%d_%H%M%S')}.json"
    if RECIPE_PATH.exists():
        shutil.copy2(RECIPE_PATH, snap_path)
    else:
        snap_path.write_text(json.dumps(recipe, indent=2, ensure_ascii=False), encoding="utf-8")

    broadcast_status = "Skipped (download mode)"
    if body.get("mode", "sync") == "sync":
        broadcast_status = _save_and_broadcast_unified_recipe(recipe)

    return {"status": "success", "snapshot_path": str(snap_path), "snapshot": str(snap_path), "comfy_broadcast": broadcast_status}


@app.get("/api/master_reference")
def get_master_reference():
    """Serves the exact 6-panel canonical turnaround sheet used by the Vision AI."""
    ref_path = vision_synthesis.MASTER_REFERENCE_PATH
    if not ref_path.exists():
        raise HTTPException(status_code=404, detail="Master reference sheet not found")
    return FileResponse(ref_path, headers={"Cache-Control": "no-cache"})


@app.get("/images/{fname}")
def get_image(fname: str):
    """Serves full render or face crop image from workspace or golden vault."""
    p = WORKSPACE_DIR / fname
    if p.exists():
        return FileResponse(p)
    cp = CROPS_DIR / fname
    if cp.exists():
        return FileResponse(cp)

    for t in ["T1", "T2", "T3", "T4", "T5"]:
        gp = GOLDEN_ANCHOR_DIR / t / fname
        if gp.exists():
            return FileResponse(gp)
        gcp = GOLDEN_ANCHOR_DIR / t / "crops" / fname
        if gcp.exists():
            return FileResponse(gcp)

    # Graceful fallback: if a crop_<file> hasn't been generated yet, serve the parent full render
    if fname.startswith("crop_"):
        parent_name = fname[5:]
        parent_p = WORKSPACE_DIR / parent_name
        if parent_p.exists():
            return FileResponse(parent_p)
        for t in ["T1", "T2", "T3", "T4", "T5"]:
            parent_gp = GOLDEN_ANCHOR_DIR / t / parent_name
            if parent_gp.exists():
                return FileResponse(parent_gp)

    raise HTTPException(status_code=404, detail="Image file not found")


@app.get("/", response_class=HTMLResponse)
def index():
    if not HTML_PATH.exists():
        raise HTTPException(status_code=500, detail="curation_studio.html not found")
    return HTMLResponse(content=HTML_PATH.read_text(encoding="utf-8"))


def main():
    uvicorn.run(app, host="127.0.0.1", port=8885)


if __name__ == "__main__":
    main()
