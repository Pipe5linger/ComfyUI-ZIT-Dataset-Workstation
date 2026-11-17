import sqlite3
c=sqlite3.connect("data/curation_manifest.db",timeout=5)
for r in c.execute("select slot_id,filename,rpg_tier,is_locked,director_note,updated_at from slot_locks where tier='T4' and slot_id=40 order by updated_at"): print(r)
