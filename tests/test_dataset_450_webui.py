"""Unit & integration tests for the 450-Dataset Balance, Sweep Review & JoyCaption WebUI."""

import json
import sys
from pathlib import Path
from PIL import Image
import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools" / "curation"))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import dataset_450_webui as webui  # noqa: E402
import run_joycaption_folder as joycap  # noqa: E402


@pytest.fixture()
def isolated_app(tmp_path, monkeypatch):
    """Isolate config, SQLite DB, and workspace directories inside tmp_path."""
    ws_dir = tmp_path / "sweeps"
    ws_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = tmp_path / "dataset_450_config.json"
    db_path = tmp_path / "dataset_450_manifest.db"

    monkeypatch.setattr(webui, "CONFIG_PATH", cfg_path)
    monkeypatch.setattr(webui, "DB_PATH", db_path)
    monkeypatch.setattr(webui, "DEFAULT_WORKSPACE_DIR", str(ws_dir))
    webui._RENDERS_CACHE["time"] = 0.0
    webui.init_db()

    client = TestClient(webui.app)
    return client, ws_dir, tmp_path


def _make_render(ws_dir: Path, fname: str, slot_id: int, tier: str, sit: int, rnd: int, seed: int, pore: float = 420.0):
    img = Image.new("RGB", (64, 64), color=(120, 80, 90))
    img.save(ws_dir / fname)
    stem = Path(fname).stem
    meta = {
        "filename": fname,
        "crop_filename": f"crop_{fname}",
        "slot_id": slot_id,
        "slot_in_tier": sit,
        "round_number": rnd,
        "tier": tier,
        "seed": seed,
        "framing": "medium",
        "pose_name": f"{tier}_S{sit:02d}_R{rnd:02d}",
        "dermal_pore_score": pore,
        "rg_color_ratio": 1.35,
        "culling_status": "PASS",
        "training_caption": f"vespera, pose {stem}",
    }
    (ws_dir / f"{stem}.meta.json").write_text(json.dumps(meta), encoding="utf-8")


def test_default_450_quota_distribution():
    quotas = webui.default_slot_quotas()
    assert len(quotas) == 65
    assert sum(quotas.values()) == 450
    assert sum(quotas[str(s)] for s in range(0, 15)) == 120
    assert sum(quotas[str(s)] for s in range(15, 25)) == 70
    assert sum(quotas[str(s)] for s in range(25, 40)) == 105
    assert sum(quotas[str(s)] for s in range(40, 50)) == 65
    assert sum(quotas[str(s)] for s in range(50, 65)) == 90


def test_soft_quota_guard_and_defect_flagging(isolated_app):
    client, ws_dir, _ = isolated_app
    # Set Slot 0 quota to 1 for fast test
    r_cfg = client.post("/api/config", json={"slot_quotas": {"0": 1}})
    assert r_cfg.status_code == 200

    _make_render(ws_dir, "T1_S01_R01.png", slot_id=0, tier="T1", sit=1, rnd=1, seed=101)
    _make_render(ws_dir, "T1_S01_R02.png", slot_id=0, tier="T1", sit=1, rnd=2, seed=102)

    # First lock succeeds
    r1 = client.post("/api/lock_render", json={"filename": "T1_S01_R01.png", "workspace_dir": str(ws_dir)})
    assert r1.status_code == 200
    assert r1.json()["status"] == "locked"

    # Second lock hits Soft Quota Guard
    r2 = client.post("/api/lock_render", json={"filename": "T1_S01_R02.png", "workspace_dir": str(ws_dir)})
    assert r2.status_code == 200
    assert r2.json()["requires_confirm"] is True

    # Force lock overrides guard
    r2f = client.post("/api/lock_render", json={"filename": "T1_S01_R02.png", "workspace_dir": str(ws_dir), "force": True})
    assert r2f.json()["status"] == "locked"

    # Flagging defect preserves existing rating & lock state (never auto-forces F)
    client.post("/api/rate_render", json={"filename": "T1_S01_R02.png", "tier": "A", "workspace_dir": str(ws_dir)})
    rf = client.post("/api/flag_defect", json={"filename": "T1_S01_R02.png", "toggle_flag": "Mutations", "workspace_dir": str(ws_dir)})
    assert rf.status_code == 200
    st = rf.json()["state"]
    assert st["rpg_tier"] == "A"
    assert st["is_locked"] is True
    assert "Mutations" in st["defect_flags"]


def test_auto_fill_purge_and_deficit_plan(isolated_app):
    client, ws_dir, _ = isolated_app
    # Set Slot 0 quota = 2, Slot 1 quota = 1, all others = 0
    zeroed = {str(i): 0 for i in range(65)}
    zeroed["0"] = 2
    zeroed["1"] = 1
    client.post("/api/config", json={"slot_quotas": zeroed})

    _make_render(ws_dir, "T1_S01_R01.png", slot_id=0, tier="T1", sit=1, rnd=1, seed=11, pore=480.0)
    _make_render(ws_dir, "T1_S01_R02.png", slot_id=0, tier="T1", sit=1, rnd=2, seed=12, pore=450.0)
    _make_render(ws_dir, "T1_S01_R03_bad.png", slot_id=0, tier="T1", sit=1, rnd=3, seed=13, pore=300.0)

    # Rate two A-tier and one F-tier
    client.post("/api/rate_render", json={"filename": "T1_S01_R01.png", "tier": "A", "workspace_dir": str(ws_dir)})
    client.post("/api/rate_render", json={"filename": "T1_S01_R02.png", "tier": "A", "workspace_dir": str(ws_dir)})
    client.post("/api/rate_render", json={"filename": "T1_S01_R03_bad.png", "tier": "F", "workspace_dir": str(ws_dir)})
    client.post("/api/flag_defect", json={"filename": "T1_S01_R03_bad.png", "toggle_flag": "Face Drift", "workspace_dir": str(ws_dir)})

    # Auto-fill fills Slot 0 (2/2), leaving Slot 1 with deficit = 1
    af = client.post("/api/auto_fill_slots", json={"workspace_dir": str(ws_dir)})
    assert af.status_code == 200
    assert af.json()["filled_count"] == 2

    # Dry-run deficit queue targets ONLY Slot 1 (need=1)
    dq = client.post("/api/queue_deficit_comfy", json={"workspace_dir": str(ws_dir), "dry_run": True})
    assert dq.status_code == 200
    dq_data = dq.json()
    assert dq_data["total_deficit"] == 1
    assert dq_data["jobs"] == [1]

    # Purge rejected removes F/B/C renders and keeps accepted files
    _make_render(ws_dir, "T1_S01_R04_b.png", slot_id=0, tier="T1", sit=1, rnd=4, seed=14, pore=410.0)
    _make_render(ws_dir, "T1_S01_R05_c.png", slot_id=0, tier="T1", sit=1, rnd=5, seed=15, pore=360.0)
    client.post("/api/rate_render", json={"filename": "T1_S01_R04_b.png", "tier": "B", "workspace_dir": str(ws_dir)})
    client.post("/api/rate_render", json={"filename": "T1_S01_R05_c.png", "tier": "C", "workspace_dir": str(ws_dir)})
    pg = client.post("/api/purge_rejected", json={"workspace_dir": str(ws_dir)})
    assert pg.status_code == 200
    assert pg.json()["deleted_renders"] == 3
    assert not (ws_dir / "T1_S01_R03_bad.png").exists()
    assert not (ws_dir / "T1_S01_R04_b.png").exists()
    assert not (ws_dir / "T1_S01_R05_c.png").exists()
    assert (ws_dir / "T1_S01_R01.png").exists()
    assert (ws_dir / "T1_S01_R02.png").exists()

    # Create explicit slots & check batch deficit queueing without mocking synthesis


def test_staging_requires_non_hardcoded_path_and_copies_without_hardlinks(isolated_app, tmp_path):
    client, ws_dir, _ = isolated_app
    zeroed = {str(i): 0 for i in range(65)}
    zeroed["0"] = 1
    client.post("/api/config", json={"slot_quotas": zeroed})
    _make_render(ws_dir, "T1_S01_R01.png", slot_id=0, tier="T1", sit=1, rnd=1, seed=21)
    client.post("/api/lock_render", json={"filename": "T1_S01_R01.png", "workspace_dir": str(ws_dir)})

    # Empty staging_dir must be rejected (zero hardcoded default)
    r_empty = client.post("/api/stage_and_caption", json={"workspace_dir": str(ws_dir), "staging_dir": "", "stage_only": True})
    assert r_empty.status_code == 400

    # Valid user-provided staging_dir copies file cleanly (not hardlinked)
    stage_dir = tmp_path / "custom_ai_toolkit_stage"
    r_ok = client.post(
        "/api/stage_and_caption",
        json={"workspace_dir": str(ws_dir), "staging_dir": str(stage_dir), "stage_only": True},
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["staged_count"] == 1
    copied_png = stage_dir / "T1_S01_R01.png"
    assert copied_png.exists()
    # Verify true file copy (different inode / nlink == 1)
    assert copied_png.stat().st_nlink == 1
    assert copied_png.stat().st_ino != (ws_dir / "T1_S01_R01.png").stat().st_ino


def test_joycaption_sanitization():
    raw = "A photograph of Vespera, a woman standing in velvet coat, hazel-green eyes, high cheekbones, sunlit street."
    cleaned = joycap.sanitize_raw_caption(raw, [r"\bhazel[- ]green eyes\b", r"\bhigh cheekbones\b"])
    assert "hazel-green" not in cleaned.lower()
    assert "high cheekbones" not in cleaned.lower()
    assert "velvet coat" in cleaned.lower()


def test_positive_quick_tags_and_recipe_ui_parity(isolated_app):
    client, ws_dir, _ = isolated_app
    _make_render(ws_dir, "T1_S01_R01.png", slot_id=0, tier="T1", sit=1, rnd=1, seed=31)
    client.post("/api/lock_render", json={"filename": "T1_S01_R01.png", "workspace_dir": str(ws_dir)})

    rp = client.post(
        "/api/flag_positive",
        json={"filename": "T1_S01_R01.png", "toggle_flag": "Perfect Face", "workspace_dir": str(ws_dir)},
    )
    assert rp.status_code == 200
    st = rp.json()["state"]
    assert "Perfect Face" in st["positive_flags"]
    assert st["is_locked"] is True

    # Toggle off removes it
    rp2 = client.post(
        "/api/flag_positive",
        json={"filename": "T1_S01_R01.png", "toggle_flag": "Perfect Face", "workspace_dir": str(ws_dir)},
    )
    assert "Perfect Face" not in rp2.json()["state"]["positive_flags"]

    # Both HTML UIs include positive and negative quick-comment buttons
    recipe_html = (REPO_ROOT / "tools" / "curation" / "curation_studio.html").read_text(encoding="utf-8")
    ds_html = (REPO_ROOT / "tools" / "curation" / "dataset_450_studio.html").read_text(encoding="utf-8")
    assert "POSITIVE_QUICK_TAGS" in recipe_html and "NEGATIVE_QUICK_TAGS" in recipe_html
    assert "POSITIVE_TAGS" in ds_html and "DEFECT_TAGS" in ds_html


def test_dedicated_recipes_and_synthesis_pipeline(isolated_app, tmp_path, monkeypatch):
    client, ws_dir, _ = isolated_app
    ds_recipe_path = tmp_path / "dataset_450_recipes.json"
    ds_dossier_path = tmp_path / "dataset_450_synthesis_dossier.json"
    monkeypatch.setattr(webui, "DATASET_RECIPE_PATH", ds_recipe_path)
    monkeypatch.setattr(webui, "DATASET_DOSSIER_PATH", ds_dossier_path)

    # /api/recipe_telemetry seeds dedicated recipe file from baseline without touching baseline
    rt = client.get("/api/recipe_telemetry")
    assert rt.status_code == 200
    assert ds_recipe_path.exists()
    assert "T1" in rt.json()["recipe"]["tiers"]

    # Create S-tier accepted render, A-tier unaccepted backup, and F-tier mutated render
    _make_render(ws_dir, "T1_S01_R01.png", slot_id=0, tier="T1", sit=1, rnd=1, seed=101, pore=490.0)
    _make_render(ws_dir, "T1_S01_R02.png", slot_id=0, tier="T1", sit=1, rnd=2, seed=102, pore=460.0)
    _make_render(ws_dir, "T1_S01_R03_bad.png", slot_id=0, tier="T1", sit=1, rnd=3, seed=103, pore=310.0)
    client.post("/api/rate_render", json={"filename": "T1_S01_R01.png", "tier": "S", "workspace_dir": str(ws_dir)})
    client.post("/api/flag_positive", json={"filename": "T1_S01_R01.png", "toggle_flag": "Perfect Face", "workspace_dir": str(ws_dir)})
    client.post("/api/rate_render", json={"filename": "T1_S01_R02.png", "tier": "A", "workspace_dir": str(ws_dir)})
    client.post("/api/flag_defect", json={"filename": "T1_S01_R02.png", "toggle_flag": "Face Drift", "workspace_dir": str(ws_dir)})
    client.post("/api/rate_render", json={"filename": "T1_S01_R03_bad.png", "tier": "F", "workspace_dir": str(ws_dir)})
    client.post("/api/flag_defect", json={"filename": "T1_S01_R03_bad.png", "toggle_flag": "Plastic Skin", "workspace_dir": str(ws_dir)})

    captured = {}

    def fake_run_synthesis(**kwargs):
        captured["guidance"] = kwargs.get("director_guidance", "")
        captured["top_names"] = [x["filename"] for x in kwargs.get("items_top", [])]
        captured["bottom_names"] = [x["filename"] for x in kwargs.get("items_bottom", [])]
        return {
            "rationale": "Mock synthesis: boosted natural skin texture.",
            "winning_set_recommendation": "set_b",
            "slider_adjustments": [],
            "lora_swaps": [],
        }

    monkeypatch.setattr(webui.vision_synthesis, "run_synthesis", fake_run_synthesis)
    monkeypatch.setattr(webui.vision_synthesis, "pick_text_model", lambda v, p: p)

    res = client.post(
        "/api/synthesize_and_queue",
        json={
            "workspace_dir": str(ws_dir),
            "active_tier": "T1",
            "auto_purge_rejected": True,
            "auto_queue": False,
        },
    )
    assert res.status_code == 200
    assert "LIKE: Perfect Face" in captured["guidance"]
    assert "DEFECTS: Plastic Skin" in captured["guidance"]
    # A-tier card with Face Drift stays in top_items, only C/F go to bottom_items
    assert "T1_S01_R02.png" in captured["top_names"]
    assert "T1_S01_R02.png" not in captured["bottom_names"]
    assert "T1_S01_R03_bad.png" in captured["bottom_names"]
    # Selective purge removed ONLY F-tier render, preserving both S-tier accepted & A-tier backup
    assert not (ws_dir / "T1_S01_R03_bad.png").exists()
    assert (ws_dir / "T1_S01_R01.png").exists()
    assert (ws_dir / "T1_S01_R02.png").exists()

    # Second call with no new ratings must NOT re-evaluate already-evaluated renders
    calls = []
    monkeypatch.setattr(webui.vision_synthesis, "run_synthesis", lambda **kw: calls.append(kw) or {})
    res2 = client.post(
        "/api/synthesize_and_queue",
        json={"workspace_dir": str(ws_dir), "active_tier": "T1", "auto_purge_rejected": False, "auto_queue": False},
    )
    assert res2.status_code == 200
    assert res2.json()["status"] == "no_new_ranked"
    assert len(calls) == 0

    # Rating a brand-new render evaluates ONLY that new render
    _make_render(ws_dir, "T1_S01_R04_new.png", slot_id=0, tier="T1", sit=1, rnd=4, seed=104, pore=470.0)
    client.post("/api/rate_render", json={"filename": "T1_S01_R04_new.png", "tier": "B", "workspace_dir": str(ws_dir)})
    res3 = client.post(
        "/api/synthesize_and_queue",
        json={"workspace_dir": str(ws_dir), "active_tier": "T1", "auto_purge_rejected": False, "auto_queue": False},
    )
    assert res3.status_code == 200
    assert len(calls) == 1
    assert [x["filename"] for x in calls[0]["items_middle"]] == ["T1_S01_R04_new.png"]
    assert calls[0]["items_top"] == []
    assert calls[0]["items_bottom"] == []
