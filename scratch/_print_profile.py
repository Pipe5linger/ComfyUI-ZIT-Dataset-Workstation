import sqlite3
p = r"D:\AI\Projects\antigravity-overdrive-sync\db\sync_state.db"
c = sqlite3.connect(p, timeout=5)
rows = c.execute("select category, name, description, confidence, frequency from developer_profile").fetchall()
for r in rows:
    print(f"[{r[0]}] {r[1]}: {r[2]} (conf: {r[3]}, freq: {r[4]})")
