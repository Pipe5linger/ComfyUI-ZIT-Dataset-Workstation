import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)
print("=== CURRENT T5 STATUS ACROSS ALL 15 SLOTS ===")
for sid in range(50, 65):
    # Check if vaulted in golden_champions
    vaulted = c.execute("select filename, rpg_tier, dermal_pore_score from golden_champions where tier='T5' and slot_id=?", (sid,)).fetchone()
    # Check best active rated in slot_locks
    best_active = c.execute("select filename, rpg_tier, is_locked, dermal_pore_score from slot_locks where tier='T5' and slot_id=? and rpg_tier in ('S', 'A') order by case rpg_tier when 'S' then 1 when 'A' then 2 else 3 end, dermal_pore_score desc limit 1", (sid,)).fetchone()
    
    status = ""
    if vaulted:
        status = f"VAULTED [{vaulted[1]}] {vaulted[0]} (Pore: {vaulted[2]:.1f})"
    elif best_active and best_active[1] == 'S':
        status = f"NEW S-TIER CHAMPION READY TO VAULT: {best_active[0]} (Pore: {best_active[3]:.1f})"
    elif best_active and best_active[1] == 'A':
        status = f"A-TIER CANDIDATE: {best_active[0]} (Pore: {best_active[3]:.1f})"
    else:
        status = "NEEDS S-TIER (Only B/C/F)"
        
    print(f"Slot {sid:02d}: {status}")
