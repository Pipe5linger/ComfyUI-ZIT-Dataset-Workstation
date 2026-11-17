import sqlite3
c=sqlite3.connect("data/curation_manifest.db",timeout=5)
print("T4 locks")
for r in c.execute("select slot_id,filename,culling_status,rpg_tier,is_locked,director_note,updated_at from slot_locks where tier='T4' order by slot_id,updated_at"): print(r)
print("recent locks any tier")
for r in c.execute("select slot_id,tier,filename,rpg_tier,updated_at from slot_locks order by updated_at desc limit 8"): print(r)
print(c.execute("select id,created_at,tier,status,substr(director_notes,1,200),substr(synthesis_response,1,300) from curation_bridge_requests where id>=39").fetchall())
