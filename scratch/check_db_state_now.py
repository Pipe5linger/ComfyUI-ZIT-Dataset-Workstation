import sqlite3

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()
print("ALL rows in slot_locks:")
cur.execute("SELECT slot_id, tier, filename, is_locked, rpg_tier, director_note FROM slot_locks")
for r in cur.fetchall():
    print(" ", r)

print("\nLast 5 rows in curation_bridge_requests:")
cur.execute("SELECT id, tier, created_at FROM curation_bridge_requests ORDER BY id DESC LIMIT 5")
for r in cur.fetchall():
    print(" ", r)
conn.close()
