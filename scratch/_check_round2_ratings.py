import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)
print("Latest bridge requests:")
for r in c.execute("select id, created_at, tier, status, substr(director_notes,1,300) from curation_bridge_requests order by id desc limit 2"):
    print(r)
print("\nAll rated cards in targeted slots:")
targeted = [50, 52, 54, 55, 56, 57, 60, 61, 62, 64]
for sid in targeted:
    rows = c.execute("select filename, rpg_tier, is_locked, director_note, dermal_pore_score, updated_at from slot_locks where tier='T5' and slot_id=? order by updated_at desc limit 4", (sid,)).fetchall()
    print(f"Slot {sid}:")
    for row in rows:
        print(f"  - {row[0]} [{row[1]}] lock={row[2]} note='{row[3]}' pore={row[4]}")
