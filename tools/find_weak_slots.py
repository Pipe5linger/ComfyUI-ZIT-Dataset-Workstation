import sqlite3

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

# Get all slots with an S or A tier in golden_champions for T1
cur.execute("""
    SELECT DISTINCT slot_id 
    FROM golden_champions 
    WHERE tier = 'T1' AND rpg_tier IN ('S', 'A') AND slot_id IS NOT NULL
    ORDER BY slot_id ASC
""")
locked_slots = [r[0] for r in cur.fetchall()]
all_slots = list(range(15))
weak_slots = [s for s in all_slots if s not in locked_slots]

print(f"Total Tier 1 Slots: {all_slots}")
print(f"Slots WITH S/A Champions: {locked_slots}")
print(f"Lacking/Weak Slots (NO S/A): {weak_slots}")

# Print details of champions per slot
print("\n--- Champions Per Slot ---")
for s in locked_slots:
    cur.execute("SELECT filename, rpg_tier, set_id, dermal_pore_score FROM golden_champions WHERE tier='T1' AND slot_id=? ORDER BY rpg_tier DESC", (s,))
    champs = cur.fetchall()
    print(f"Slot {s:02d}: {len(champs)} champions -> {[f'{c[0]} ({c[1]}/{c[2]})' for c in champs]}")

conn.close()
