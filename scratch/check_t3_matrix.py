import json

with open("data/zit_matrix_poses_2275.json", "r", encoding="utf-8") as f:
    d = json.load(f)

t3 = d.get("tier3", {})
print("Type of tier3:", type(t3))
if isinstance(t3, dict):
    print("Keys in tier3:", list(t3.keys())[:10])
elif isinstance(t3, list):
    print("Length of tier3:", len(t3))
    print("Sample tier3 item keys:", list(t3[0].keys()))
