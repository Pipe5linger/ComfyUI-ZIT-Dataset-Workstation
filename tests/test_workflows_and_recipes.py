"""
Public Workflow Graph & Recipe Integrity Tests (`v2.0.0`).
Validates all tracked ComfyUI GUI workflows and recipe/API templates for
structural graph integrity, node layout presence, and zero hardcoded local paths.
"""

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARDCODED_PAT = re.compile(r"([dD]:[/\\]{1,2}AI|[cC]:[/\\]{1,2}Users[/\\]{1,2}boben)", re.IGNORECASE)

EXPECTED_PUBLIC_WORKFLOWS = {
    "workflows/Vespera_LoRA_StressTest_Lab.json",
    "workflows/Vespera_Phase2_3500_Solo_CosplayPro.json",
    "workflows/Vespera_Phase2_3500_Solo_HyperStudio.json",
    "workflows/Vespera_Phase2_3500_Solo_Minimal.json",
    "workflows/Vespera_ZIT_Cosplay_Pro_Upscale_FaceDetailer.json",
    "workflows/Vespera_ZIT_Master_Phase_Canvas.json",
    "workflows/Vespera_v2_Phase1_HyperStudio.json",
    "workflows/ZIT_Phase1_HyperStudio_Template.json",
}

PUBLIC_RECIPE_AND_TEMPLATE_FILES = [
    "data/phase2_3500_solo_recipe.json",
    "data/phase2_3500_cosplay_recipe.json",
    "data/cosplay_lora_recipes.json",
    "data/dataset_450_recipes.json",
    "data/tier_lora_recipes_phase1.json",
    "data/tier_lora_recipes_phase1_template.json",
    "data/phase1_api_prompt_template.json",
    "data/phase1_api_prompt_template_facedetailer.json",
]


def test_public_workflows_graph_integrity():
    tracked_wfs = set(
        subprocess.check_output(["git", "ls-files", "workflows/*.json"], cwd=ROOT, text=True).splitlines()
    )
    assert tracked_wfs == EXPECTED_PUBLIC_WORKFLOWS

    for rel in sorted(tracked_wfs):
        p = ROOT / rel
        raw = p.read_text(encoding="utf-8")
        assert not HARDCODED_PAT.findall(raw), f"Hardcoded local path found in {rel}"

        graph = json.loads(raw)
        assert isinstance(graph, dict), f"{rel} must be a JSON object"
        assert isinstance(graph.get("nodes"), list) and len(graph["nodes"]) > 0, f"{rel} missing GUI nodes"
        assert isinstance(graph.get("links"), list), f"{rel} missing GUI links"

        node_ids = set()
        for node in graph["nodes"]:
            assert "id" in node and "type" in node, f"{rel} node missing id/type: {node}"
            assert "pos" in node and "size" in node, f"{rel} node {node.get('id')} missing layout pos/size"
            node_ids.add(node["id"])

        for link in graph["links"]:
            assert isinstance(link, list) and len(link) >= 5, f"{rel} invalid link entry: {link}"
            origin_id = link[1]
            target_id = link[3]
            assert origin_id in node_ids, f"{rel} link {link[0]} references missing origin node {origin_id}"
            assert target_id in node_ids, f"{rel} link {link[0]} references missing target node {target_id}"


def test_public_recipes_and_api_templates_valid():
    for rel in PUBLIC_RECIPE_AND_TEMPLATE_FILES:
        p = ROOT / rel
        assert p.is_file(), f"Missing public recipe/template file: {rel}"
        raw = p.read_text(encoding="utf-8")
        assert not HARDCODED_PAT.findall(raw), f"Hardcoded local path found in {rel}"
        parsed = json.loads(raw)
        assert isinstance(parsed, dict) and len(parsed) > 0, f"{rel} parsed empty or non-dict"
