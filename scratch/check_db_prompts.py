import sqlite3

conn = sqlite3.connect('data/curation_manifest.db')
c = conn.cursor()

c.execute("SELECT filename, slot_id, user_rating, director_note, prompt FROM candidates WHERE filename IN ('T3_S08_R401.png', 'T3_S12_R402.png', 'T3_S08_R403.png', 'T3_S12_R404.png')")
rows = c.fetchall()
for r in rows:
    print(f"File: {r[0]}, Slot: {r[1]}, Rating: {r[2]}")
    print(f"Note: {r[3]}")
    print(f"Prompt: {r[4][:300]}...")
    print("="*60)
conn.close()
