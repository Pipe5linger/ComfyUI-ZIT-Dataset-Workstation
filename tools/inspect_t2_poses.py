import json

with open("data/zit_t2_poses_350.json", "r", encoding="utf-8") as f:
    poses = json.load(f)

print(f"Total T2 poses: {len(poses)}")
for i in range(min(10, len(poses))):
    p = poses[i]
    print(f"\nSlot {i+15} (T2_S{i+1:02d}):")
    if isinstance(p, dict):
        print("  Pose:", p.get("pose_description") or p.get("pose") or p.get("action"))
        print("  Framing/Camera:", p.get("camera_angle") or p.get("framing"))
        print("  Wardrobe/State:", p.get("wardrobe") or p.get("styling"))
    else:
        print("  Raw:", str(p)[:120])
