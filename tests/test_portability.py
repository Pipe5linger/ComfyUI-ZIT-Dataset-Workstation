"""
Cross-Platform Portability & Fresh-Install Tests (`zit_paths`).
Verifies environment overrides, clean active runtime files (0 hardcoded user paths),
and local `.env` parity on the workstation.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import zit_content_packs as cp  # noqa: E402
import zit_paths as zp  # noqa: E402

HARDCODED_PAT = re.compile(r"([dD]:[/\\]{1,2}AI|[cC]:[/\\]{1,2}Users[/\\]{1,2}boben)", re.IGNORECASE)


def test_zit_paths_env_overrides(monkeypatch, tmp_path):
    custom_comfy = tmp_path / "ComfyUI_Portable"
    custom_out = tmp_path / "CustomOut"
    custom_ws = tmp_path / "CustomWS"

    monkeypatch.setenv("ZIT_COMFY_ROOT", str(custom_comfy))
    monkeypatch.setenv("ZIT_COMFY_OUTPUT_DIR", str(custom_out))
    monkeypatch.setenv("ZIT_WORKSPACE_DIR", str(custom_ws))
    monkeypatch.setenv("ZIT_COMFY_URL", "http://127.0.0.1:9199/")
    monkeypatch.setenv("ZIT_OLLAMA_URL", "http://127.0.0.1:11500/")
    cp.reload_pack_cache()

    assert zp.get_comfy_root() == custom_comfy
    assert zp.get_comfy_output_dir() == custom_out
    assert zp.get_workspace_dir() == custom_ws
    assert zp.get_comfy_loras_dir() == custom_comfy / "models" / "loras"
    assert zp.get_comfy_custom_nodes_dir() == custom_comfy / "custom_nodes" / "ComfyUI-Vespera-ZIT"
    assert zp.get_comfy_workflows_dir() == custom_comfy / "user" / "default" / "workflows"
    assert zp.get_comfy_url() == "http://127.0.0.1:9199"
    assert zp.get_ollama_url() == "http://127.0.0.1:11500"
    assert "D:\\AI" not in str(zp.get_comfy_root())


def test_no_hardcoded_local_paths_in_active_runtime():
    active_files = [
        "zit_paths.py",
        "zit_content_packs.py",
        "zit_nodes.py",
        "zit_data.py",
        "zit_matrix_sequencer_node.py",
        "zit_prompt_caption_compiler_node.py",
        "zit_output_path_node.py",
        "auto_parameter_mutator_node.py",
        "dynamic_backbone_loader_node.py",
        "qwen_vision_critic_node.py",
        "realism_ranker_webui.py",
        "scripts/sync_to_comfy.py",
        "tools/curation/dataset_450_webui.py",
        "tools/curation/dataset_450_studio.html",
        "tools/curation/recipe_core.py",
        "tools/curation/vespera_bridge_worker.py",
        "data/dataset_450_config.example.json",
        ".env.example",
        "requirements.txt",
    ]
    for rel in active_files:
        text = (ROOT / rel).read_text(encoding="utf-8")
        hits = HARDCODED_PAT.findall(text)
        assert not hits, f"Hardcoded local path found in {rel}: {hits}"


def test_bobby_local_env_parity(monkeypatch):
    for var in (
        "ZIT_COMFY_ROOT",
        "ZIT_COMFY_OUTPUT_DIR",
        "ZIT_COMFY_LORAS_DIR",
        "ZIT_WORKSPACE_DIR",
    ):
        monkeypatch.delenv(var, raising=False)
    cp.reload_pack_cache()

    if (ROOT / ".env").is_file():
        assert zp.get_comfy_root() == Path(r"D:\AI\Projects\ComfyUI")
        assert zp.get_comfy_output_dir() == Path(r"D:\AI\Projects\ComfyUI\output")
