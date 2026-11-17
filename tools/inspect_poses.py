import json

with open("data/zit_t1_poses_525.json", "r", encoding="utf-8") as f:
    poses = json.load(f)

print(f"Total poses loaded: {len(poses)}")
target_slots = [0, 2, 3, 4, 7, 9, 12]
for s in target_slots:
    if s < len(poses):
        p = poses[s]
        print(f"\nSlot {s:02d} (T1_S{s+1:02d}):")
        if isinstance(p, dict):
            print("  Name/Pose:", p.get("pose_description") or p.get("pose") or p.get("description") or p.get("action"))
            print("  Camera/Angle:", p.get("camera_angle") or p.get("camera") or p.get("framing"))
        else:
            print("  Raw:", str(p)[:120])
