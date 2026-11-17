import sqlite3
c=sqlite3.connect("data/curation_manifest.db",timeout=5)
for r in c.execute("select slot_id,filename,rpg_tier,is_locked,is_skipped,updated_at from slot_locks where tier='T4' and slot_id in (40,45,48) order by slot_id,updated_at"): print(r)
