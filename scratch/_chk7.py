import sqlite3,json
c=sqlite3.connect("data/curation_manifest.db",timeout=5)
print(c.execute("select tier,count(*) from golden_champions group by tier").fetchall())
p=json.load(open("data/zit_50_pose_slots.json",encoding="utf-8")) if __import__("os").path.exists("data/zit_50_pose_slots.json") else None
if p:
    sl=p if isinstance(p,list) else p.get("slots",p)
    print(type(sl),len(sl))
    t5=[x for x in sl if isinstance(x,dict) and "5" in str(x.get("tier",""))[:7]]
    print(len(t5),[x.get("slot_id") for x in t5])
