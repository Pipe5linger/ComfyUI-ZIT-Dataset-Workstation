import sqlite3

conn = sqlite3.connect('data/curation_manifest.db')
c = conn.cursor()
c.execute("SELECT slot_id, tier, filename, rpg_tier, director_note FROM golden_champions WHERE tier='T3' ORDER BY slot_id")
print("GOLDEN CHAMPIONS T3:")
for row in c.fetchall():
    print(f"Slot {row[0]}: {row[2]} [{row[3]}] - {row[4]}")

print("\nSLOT LOCKS T3:")
c.execute("SELECT slot_id, tier, filename, rpg_tier, is_locked, director_note FROM slot_locks WHERE tier='T3' ORDER BY slot_id")
for row in c.fetchall():
    print(f"Slot {row[0]}: {row[2]} [{row[3]}] Locked={row[4]} - {row[5]}")
conn.close()
