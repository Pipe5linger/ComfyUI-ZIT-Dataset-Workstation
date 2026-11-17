import json
m=json.load(open("data/zit_matrix_poses_2275.json",encoding="utf-8"))
t=m["tier5"]; print(type(t), len(t))
x=t if isinstance(t,list) else list(t.values())
import collections
print(repr(x[0])[:600])
att=set(str(e.get("attire") or e.get("wardrobe"))[:60] for e in (x if isinstance(x[0],dict) else []))
print("unique attire:",len(att))
