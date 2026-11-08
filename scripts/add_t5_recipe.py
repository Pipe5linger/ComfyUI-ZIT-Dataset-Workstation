import copy, json, shutil, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LORA_DIR = Path(r"D:\AI\Projects\ComfyUI\models\loras")
explicit = sorted(p.name for p in LORA_DIR.glob("*.safetensors") if p.name.upper().startswith(("XXX_", "NSFW_")))
print("explicit-category LoRAs found:", explicit)
(ROOT / "data" / "backups").mkdir(parents=True, exist_ok=True)

for fname in ("tier_lora_recipes_phase1.json", "tier_lora_recipes_phase1_template.json"):
    p = ROOT / "data" / fname
    data = json.loads(p.read_text(encoding="utf-8"))
    if "T5" in data["tiers"]:
        print(fname, "already has T5 - skipped"); continue
    shutil.copy2(p, ROOT / "data" / "backups" / f"{p.stem}_preT5_{time.strftime('%Y%m%d_%H%M%S')}.json")
    t5 = copy.deepcopy(data["tiers"]["T2"])            # T2 (anatomy/boudoir) is the closest baseline
    if "sets" not in t5:
        base_loras = copy.deepcopy(t5.get("loras", []))[:3]
        t5["active_set"] = "set_a"
        t5["sets"] = {
            "set_a": {"name": "After-Hours Primary", "loras": copy.deepcopy(base_loras)},
            "set_b": {"name": "Chiaroscuro Intimate", "loras": copy.deepcopy(base_loras)},
            "set_c": {"name": "Haute Bondage Editorial", "loras": copy.deepcopy(base_loras)},
        }
    t5["name"] = "Tier 5: Explicit After-Hours, Haute Bondage & Uninhibited Poses"
    t5["description"] = "Explicit after-hours tier: anatomy fidelity, harness/restraint wardrobe, low-key cinematic rigs, intact identity and natural dermal texture."
    for i, (sk, sv) in enumerate(t5.get("sets", {}).items()):
        if explicit and sv.get("loras"):
            sv["loras"][-1] = {"lora": explicit[i % len(explicit)], "strength_model": 0.22,
                               "strength_clip": 0.11, "enabled": True, "role": "explicit-tier intimate modifier"}
    act = t5.get("active_set", "set_a")
    if act in t5.get("sets", {}):
        t5["loras"] = copy.deepcopy(t5["sets"][act]["loras"])
    data["tiers"]["T5"] = t5
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(fname, "-> added T5")
