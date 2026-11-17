import json

with open("data/zit_t3_poses_525.json", "r", encoding="utf-8") as f:
    poses = json.load(f)

print(f"Total T3 poses: {len(poses)}")
for i in range(min(5, len(poses))):
    p = poses[i]
    print(f"\nSlot {i+25} (T3_S{i+1:02d}):")
    if isinstance(p, dict):
        print("  Pose:", p.get("pose_description") or p.get("pose") or p.get("action"))
        print("  Wardrobe:", p.get("wardrobe") or p.get("outfit"))
        print("  Camera:", p.get("camera_angle") or p.get("framing"))
    else:
        print("  Raw:", str(p)[:120])
