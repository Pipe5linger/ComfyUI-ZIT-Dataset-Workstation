import sqlite3

conn = sqlite3.connect("data/curation_manifest.db", timeout=5.0)
cur = conn.cursor()

# Check if slot_id is currently the PRIMARY KEY in slot_locks
cur.execute("PRAGMA table_info(slot_locks)")
cols_info = cur.fetchall()
print("Before migration PRAGMA table_info(slot_locks):")
for c in cols_info:
    print(" ", c)

# Migrate slot_locks so filename is PRIMARY KEY
cur.execute("""
    CREATE TABLE IF NOT EXISTS slot_locks_new (
        slot_id INTEGER,
        tier TEXT,
        filename TEXT PRIMARY KEY,
        crop_filename TEXT,
        dermal_pore_score REAL,
        rg_color_ratio REAL,
        culling_status TEXT,
        training_caption TEXT,
        active_lora_stack TEXT,
        set_id TEXT,
        set_name TEXT,
        is_locked INTEGER DEFAULT 0,
        is_archived INTEGER DEFAULT 0,
        notes TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        composite_parity_score REAL DEFAULT 0.0,
        rpg_tier TEXT DEFAULT 'B',
        is_skipped INTEGER DEFAULT 0,
        director_note TEXT DEFAULT ''
    )
""")

cur.execute("""
    INSERT OR REPLACE INTO slot_locks_new 
    (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status, training_caption, 
     active_lora_stack, set_id, set_name, is_locked, is_archived, notes, updated_at, composite_parity_score, rpg_tier, is_skipped, director_note)
    SELECT slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status, training_caption, 
           active_lora_stack, set_id, set_name, is_locked, is_archived, notes, updated_at, composite_parity_score, rpg_tier, is_skipped, director_note
    FROM slot_locks
    WHERE filename IS NOT NULL AND filename != ''
""")

cur.execute("DROP TABLE slot_locks")
cur.execute("ALTER TABLE slot_locks_new RENAME TO slot_locks")
conn.commit()

cur.execute("PRAGMA table_info(slot_locks)")
print("\nAfter migration PRAGMA table_info(slot_locks):")
for c in cur.fetchall():
    print(" ", c)

conn.close()
