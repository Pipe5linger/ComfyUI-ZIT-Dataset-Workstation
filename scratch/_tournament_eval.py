import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)

print("=== SET PERFORMANCE TOURNAMENT across ALL TIERS ===")
print("Formula: Winner = argmax(S + A)\n")

for tier in ["T1", "T2", "T3", "T4", "T5"]:
    # Query all rated cards (from both slot_locks and golden_champions) for each set
    query = """
        SELECT set_id, set_name,
               SUM(CASE WHEN rpg_tier = 'S' THEN 1 ELSE 0 END) as s_count,
               SUM(CASE WHEN rpg_tier = 'A' THEN 1 ELSE 0 END) as a_count,
               SUM(CASE WHEN rpg_tier IN ('S', 'A') THEN 1 ELSE 0 END) as total_sa,
               AVG(dermal_pore_score) as avg_pore
        FROM (
            SELECT set_id, set_name, rpg_tier, dermal_pore_score FROM golden_champions WHERE tier = ?
            UNION ALL
            SELECT set_id, set_name, rpg_tier, dermal_pore_score FROM slot_locks WHERE tier = ? AND rpg_tier IN ('S', 'A')
        )
        WHERE set_id IS NOT NULL AND set_id != ''
        GROUP BY set_id
        ORDER BY total_sa DESC, s_count DESC, avg_pore DESC
    """
    rows = c.execute(query, (tier, tier)).fetchall()
    print(f"--- {tier} SET TOURNAMENT ---")
    if not rows:
        # Fallback to golden_champions alone if slot_locks were cleared
        rows = c.execute("""
            SELECT set_id, set_name,
                   SUM(CASE WHEN rpg_tier = 'S' THEN 1 ELSE 0 END) as s_count,
                   SUM(CASE WHEN rpg_tier = 'A' THEN 1 ELSE 0 END) as a_count,
                   SUM(CASE WHEN rpg_tier IN ('S', 'A') THEN 1 ELSE 0 END) as total_sa,
                   AVG(dermal_pore_score) as avg_pore
            FROM golden_champions WHERE tier = ?
            GROUP BY set_id
            ORDER BY total_sa DESC, s_count DESC, avg_pore DESC
        """, (tier,)).fetchall()

    for i, r in enumerate(rows):
        crown = "👑 WINNER" if i == 0 else "  "
        print(f"  {crown} Set '{r[0]}' ({r[1]}): S={r[2]}, A={r[3]} | Total (S+A) = {r[4]} | Avg Pore = {r[5]:.1f}")
    print()
