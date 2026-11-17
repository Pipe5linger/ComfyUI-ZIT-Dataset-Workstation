import json
w=json.load(open("data/wardrobe_vault.json",encoding="utf-8"))
def show(o,d=0,n=0):
    if isinstance(o,dict):
        for k,v in list(o.items())[:12]:
            print("  "*d+str(k), (f"[{len(v)}]" if isinstance(v,(list,dict)) else repr(v)[:90]))
            if d<2 and isinstance(v,(dict,list)): show(v,d+1)
    elif isinstance(o,list) and o:
        print("  "*d+"e.g.",repr(o[0])[:140])
show(w)
m=json.load(open("data/zit_matrix_poses_2275.json",encoding="utf-8"))
print(type(m), list(m)[:8] if isinstance(m,dict) else len(m))
