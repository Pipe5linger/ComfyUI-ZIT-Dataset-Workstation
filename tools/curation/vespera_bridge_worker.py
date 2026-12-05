"""
tools/curation/vespera_bridge_worker.py
=======================================
Vespera Transatlantic Neural Link Bridge Engine.
Reads incoming curation requests from Bobby in the Curation Studio,
executes surgical recipe updates, flushes champions into the Golden Vault,
and dispatches ComfyUI generation batches.
"""

import os
import sys
import json
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from zit_paths import get_workspace_dir  # noqa: E402

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "curation_manifest.db"
RECIPE_PATH = DATA_DIR / "tier_lora_recipes_phase1.json"
WORKSPACE_DIR = get_workspace_dir()
GOLDEN_VAULT_DIR = WORKSPACE_DIR / "Golden_Vault_Archive"
LATEST_REQ_PATH = DATA_DIR / "latest_vespera_bridge_request.json"

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=5.0)
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn

def get_latest_request():
    if not LATEST_REQ_PATH.exists():
        return None
    try:
        return json.loads(LATEST_REQ_PATH.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"Error reading latest request: {e}")
        return None

def flush_champions_and_apply(tier: str, slider_adjustments: list, lora_swaps: list, new_active_set: str = "set_a", queue_next: bool = True, batch_count: int = 15):
    batch_count = max(1, min(30, int(batch_count)))
    """
    Applies Vespera's calibrated recipe changes, flushes locked champions,
    syncs to ComfyUI, and queues the next round.
    """
    tier = str(tier).upper()
    if not tier.startswith("T"):
        tier = f"T{tier}"

    # 1. Update recipe JSON
    if not RECIPE_PATH.exists():
        raise FileNotFoundError(f"Recipe path not found: {RECIPE_PATH}")

    with open(RECIPE_PATH, "r", encoding="utf-8") as f:
        recipe = json.load(f)

    tier_def = recipe.get("tiers", {}).get(tier, {})
    sets_dict = tier_def.get("sets", {})

    if new_active_set and new_active_set in sets_dict:
        tier_def["active_set"] = new_active_set

    # Apply slider adjustments
    for adj in slider_adjustments:
        target_set = adj.get("set", tier_def.get("active_set", "set_a"))
        target_lora = adj.get("lora", "")
        m_str = float(adj.get("new_strength_model", adj.get("new_strength", 0.0)))
        c_str = float(adj.get("new_strength_clip", round(m_str * 0.5, 2)))

        if target_set in sets_dict:
            for l_entry in sets_dict[target_set].get("loras", []):
                if target_lora.lower() in l_entry.get("lora", "").lower() or l_entry.get("lora", "").lower() in target_lora.lower():
                    l_entry["strength_model"] = round(m_str, 2)
                    l_entry["strength_clip"] = round(c_str, 2)

    # Apply LoRA swaps
    for swap in lora_swaps:
        t_set = swap.get("set", "set_a")
        new_l = swap.get("new_lora", "")
        old_l = swap.get("old_lora", "")
        m_str = float(swap.get("strength_model", 0.25))
        c_str = float(swap.get("strength_clip", round(m_str * 0.5, 2)))
        role_desc = swap.get("role", "Vespera Neural Link calibrated LoRA")

        if t_set in sets_dict and new_l:
            cur_loras = sets_dict[t_set].get("loras", [])
            swapped = False
            for entry in cur_loras:
                if old_l and (old_l.lower() in entry.get("lora", "").lower() or entry.get("lora", "").lower() in old_l.lower()):
                    entry["lora"] = new_l
                    entry["strength_model"] = m_str
                    entry["strength_clip"] = c_str
                    entry["role"] = role_desc
                    swapped = True
                    break
            if not swapped:
                if len(cur_loras) < 4:
                    cur_loras.append({
                        "lora": new_l,
                        "strength_model": m_str,
                        "strength_clip": c_str,
                        "enabled": True,
                        "role": role_desc
                    })
                elif cur_loras:
                    for cand_idx in range(len(cur_loras) - 1, -1, -1):
                        if not cur_loras[cand_idx].get("lora", "").startswith(("Body_", "Body-")):
                            cur_loras[cand_idx] = {
                                "lora": new_l,
                                "strength_model": m_str,
                                "strength_clip": c_str,
                                "enabled": True,
                                "role": role_desc
                            }
                            break
                    else:
                        cur_loras[-1] = {
                            "lora": new_l,
                            "strength_model": m_str,
                            "strength_clip": c_str,
                            "enabled": True,
                            "role": role_desc
                        }

    # Update active set fallback
    active_set_key = tier_def.get("active_set", "set_a")
    tier_def["loras"] = sets_dict.get(active_set_key, {}).get("loras", [])

    with open(RECIPE_PATH, "w", encoding="utf-8") as f:
        json.dump(recipe, f, indent=2)

    print(f"[+] Updated recipe for {tier} (Active Set: {active_set_key})")

    # 2. Flush locked champions into Golden Vault Archive & SQLite
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio,
               active_lora_stack, set_id, set_name, rpg_tier, director_note
        FROM slot_locks WHERE is_locked = 1
    """)
    locked_rows = cur.fetchall()

    target_vault_dir = GOLDEN_VAULT_DIR / tier
    target_vault_dir.mkdir(parents=True, exist_ok=True)
    flushed_count = 0

    for r in locked_rows:
        sid, r_tier, fname, crop_fn, pore_s, rg_r, stack_json, set_id, set_name, rpg_tier, dnote = r
        src_file = WORKSPACE_DIR / fname
        if src_file.exists():
            dst_file = target_vault_dir / fname
            shutil.copy2(src_file, dst_file)
            cur.execute("""
                INSERT OR REPLACE INTO golden_champions
                (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio,
                 active_lora_stack, set_id, set_name, rpg_tier, director_note, flushed_at, composite_parity_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, 0.85)
            """, (sid, tier, fname, crop_fn, pore_s, rg_r, stack_json, set_id, set_name, rpg_tier or "A", dnote or ""))
            flushed_count += 1

    # Clear unlocked renders
    cur.execute("DELETE FROM slot_locks WHERE is_locked = 0")
    conn.commit()
    conn.close()
    print(f"[+] Flushed {flushed_count} locked champions into Golden Vault Archive/{tier}")

    # 3. Safe sync to ComfyUI
    sync_script = BASE_DIR / "scripts" / "sync_to_comfy.py"
    if sync_script.exists():
        os.system(f'python "{sync_script}"')
        print("[+] Safely synced to ComfyUI custom nodes (Zero Hardlinks)")

    # 4. Trigger queue if requested
    queue_result = "ComfyUI queue skipped"
    if queue_next:
        from tools.curation.curation_studio_webui import trigger_comfy_auto_queue
        queue_result = trigger_comfy_auto_queue(batch_count=batch_count, updated_recipe=recipe, active_tier=tier)
        print(f"[+] ComfyUI Queue Result: {queue_result}")

    # Update bridge request status in DB
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE curation_bridge_requests
        SET status = 'completed',
            synthesis_response = ?
        WHERE id = (SELECT MAX(id) FROM curation_bridge_requests)
    """, (json.dumps({
        "flushed_count": flushed_count,
        "active_set": active_set_key,
        "adjustments": slider_adjustments,
        "swaps": lora_swaps,
        "queue_result": queue_result
    }),))
    conn.commit()
    conn.close()

    return {
        "status": "success",
        "flushed_count": flushed_count,
        "queue_result": queue_result
    }

if __name__ == '__main__':
    req = get_latest_request()
    if req:
        print(f"=== Latest Curation Request ===")
        print(f"Tier: {req.get('tier')} | Items: {req.get('item_count')}")
        print(f"Top Candidates: {len(req.get('top_candidates', []))}")
        print(f"Bottom Candidates: {len(req.get('bottom_candidates', []))}")
        print(f"Director Notes: {req.get('director_notes')}")
    else:
        print("No bridge requests found.")
