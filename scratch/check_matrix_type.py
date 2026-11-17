import json

with open("data/zit_matrix_poses_2275.json", "r", encoding="utf-8") as f:
    d = json.load(f)

print("Type of zit_matrix_poses_2275:", type(d))
if isinstance(d, dict):
    print("Keys:", list(d.keys())[:10])
    for k in list(d.keys())[:2]:
        print(f"Sample item for key {k}:", type(d[k]))
elif isinstance(d, list):
    print("List length:", len(d))
    print("First item type:", type(d[0]))
