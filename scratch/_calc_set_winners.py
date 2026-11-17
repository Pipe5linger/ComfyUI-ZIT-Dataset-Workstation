import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)

print("🏆 TOURNAMENT BREAKDOWN: S + A Yield by Set per Tier\n")
tiers = ["T1", "T2", "T3", "T4", "T5"]

for t in tiers:
    print(f"==================================================")
    print(f"📊 {t} TOURNAMENT STANDINGS:")
    rows = c.execute("""
        SELECT set_id, set_name, 
               sum(case when rpg_tier='S' then 1 else 0 end) as s_count,
               sum(case when rpg_tier='A' then 1 else 0 end) as a_count,
               count(*) as total
        FROM golden_champions 
        WHERE tier=? 
        GROUP BY set_id, set_name
        ORDER BY s_count DESC, a_count DESC, total DESC
    """, (t,)).fetchall()
    
    for rank, r in enumerate(rows, 1):
        s_cnt = r[2] or 0
        a_cnt = r[3] or 0
        total_sa = s_cnt + a_cnt
        winner_mark = "👑 WINNER (CROWNED)" if rank == 1 else "   "
        print(f"  {winner_mark} [{r[0]}] {r[1]}")
        print(f"       -> S-Tier: {s_cnt} | A-Tier: {a_cnt} | S+A Total: {total_sa}/{r[4]}")
    print()
