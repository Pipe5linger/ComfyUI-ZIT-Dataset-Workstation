import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)
print("=== GOLDEN CHAMPIONS (THE 65 VAULTED WINNERS) SET BREAKDOWN ===")
for tier in ["T1", "T2", "T3", "T4", "T5"]:
    rows = c.execute("""
        SELECT set_id, set_name,
               SUM(CASE WHEN rpg_tier = 'S' THEN 1 ELSE 0 END) as s_count,
               SUM(CASE WHEN rpg_tier = 'A' THEN 1 ELSE 0 END) as a_count,
               COUNT(*) as total_champions,
               AVG(dermal_pore_score) as avg_pore
        FROM golden_champions
        WHERE tier = ?
        GROUP BY set_id
        ORDER BY total_champions DESC, s_count DESC, avg_pore DESC
    """, (tier,)).fetchall()
    print(f"\n[{tier}] Champions Origin:")
    for i, r in enumerate(rows):
        crown = "👑 WINNER" if i == 0 else "  "
        print(f"  {crown} Set '{r[0]}' ({r[1]}): {r[2]} S-Tier, {r[3]} A-Tier | Total Champions = {r[4]} | Avg Pore = {r[5]:.1f}")
