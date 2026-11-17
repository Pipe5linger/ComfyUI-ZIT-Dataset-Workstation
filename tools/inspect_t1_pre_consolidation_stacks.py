import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

cur.execute("""
    SELECT DISTINCT set_id, set_name, active_lora_stack 
    FROM golden_champions 
    WHERE tier = 'T1' AND active_lora_stack IS NOT NULL AND active_lora_stack != ''
""")
rows = cur.fetchall()
print(f"Total distinct stacks for T1 in golden_champions: {len(rows)}")
for r in rows:
    set_id, set_name, stack = r
    print(f"\n--- Set ID: {set_id} | Name: {set_name} ---")
    try:
        parsed = json.loads(stack)
        if isinstance(parsed, list):
            for item in parsed:
                print(f"  {item.get('lora')}: model={item.get('strength_model')}, clip={item.get('strength_clip')}")
        else:
            print(parsed)
    except Exception:
        print(stack)

# Also check slot_locks for T1
cur.execute("""
    SELECT DISTINCT set_id, set_name, active_lora_stack 
    FROM slot_locks 
    WHERE tier = 'T1' AND active_lora_stack IS NOT NULL AND active_lora_stack != ''
""")
rows2 = cur.fetchall()
print(f"\nTotal distinct stacks for T1 in slot_locks: {len(rows2)}")
for r in rows2:
    set_id, set_name, stack = r
    print(f"\n--- [slot_locks] Set ID: {set_id} | Name: {set_name} ---")
    try:
        parsed = json.loads(stack)
        if isinstance(parsed, list):
            for item in parsed:
                print(f"  {item.get('lora')}: model={item.get('strength_model')}, clip={item.get('strength_clip')}")
        else:
            print(parsed)
    except Exception:
        print(stack)

conn.close()
