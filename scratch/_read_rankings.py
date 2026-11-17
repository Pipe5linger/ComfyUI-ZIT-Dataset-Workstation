import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)
print("Latest bridge requests:")
for r in c.execute("select id, created_at, tier, status, substr(director_notes,1,300) from curation_bridge_requests order by id desc limit 3"):
    print(r)
print("\nT5 slot locks count & breakdown:")
print(c.execute("select rpg_tier, is_locked, count(*) from slot_locks where tier='T5' group by rpg_tier, is_locked").fetchall())
print("\nT5 cards with director notes:")
for r in c.execute("select slot_id, filename, rpg_tier, is_locked, director_note from slot_locks where tier='T5' and director_note != '' order by slot_id"):
    print(r)
