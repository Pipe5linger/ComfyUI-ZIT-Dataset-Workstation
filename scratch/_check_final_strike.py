import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)
rows = c.execute("select filename, rpg_tier, is_locked, dermal_pore_score, updated_at from slot_locks where tier='T5' and slot_id in (54, 56) order by updated_at desc limit 10").fetchall()
print(f"Total cards recorded for Slots 54 & 56: {len(rows)}")
for r in rows:
    print(f"  {r[0]} [{r[1]}] lock={r[2]} pore={r[3]} ({r[4]})")
