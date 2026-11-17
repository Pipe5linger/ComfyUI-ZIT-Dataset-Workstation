import sqlite3
c=sqlite3.connect("data/curation_manifest.db",timeout=5)
for r in c.execute("select slot_id,filename,rpg_tier,is_locked,is_skipped,updated_at from slot_locks where tier='T4' and is_locked=1 order by slot_id"): print(r)
print(c.execute("select slot_id,filename,rpg_tier from golden_champions where tier='T4' order by slot_id").fetchall())
