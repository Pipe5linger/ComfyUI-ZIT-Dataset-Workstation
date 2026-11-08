import json, shutil, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import zit_data as z

DATA = ROOT / "data"
(DATA / "backups").mkdir(parents=True, exist_ok=True)
rigs = z.DIRECTOR_RIG_CONFIGS
out = []
for i, cfg in enumerate(z.LORA_TIER5_EXPLICIT):
    rig = rigs.get(cfg.get("rig"), {})
    out.append({
        "pose_index": i, "archetype_block": i // 15, "slot_in_block": i % 15,
        "tier": "T5", "name": cfg["name"], "framing": "medium",
        "pose": cfg["pose"], "expression": cfg["expression"], "attire": cfg["attire"],
        "env": cfg["env"], "physics": cfg["physics"], "rig": cfg["rig"],
        "lighting": ", ".join(x for x in [rig.get("lighting"), rig.get("lut")] if x),
        "optics": ", ".join(x for x in [rig.get("director"), rig.get("camera")] if x),
    })
assert len(out) == 150, len(out)
(DATA / "zit_t5_poses_150.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

slots_p = DATA / "zit_50_pose_slots.json"
shutil.copy2(slots_p, DATA / "backups" / f"zit_50_pose_slots_preT5_{time.strftime('%Y%m%d_%H%M%S')}.json")
slots = json.loads(slots_p.read_text(encoding="utf-8"))
slots["tier5"] = [dict(x) for x in out[:15]]          # archetype block 0 = default slot content
slots_p.write_text(json.dumps(slots, indent=2, ensure_ascii=False), encoding="utf-8")
print("wrote zit_t5_poses_150.json (150) and tier5 key (15) into zit_50_pose_slots.json")

