import sqlite3
p = r"D:\AI\Projects\antigravity-overdrive-sync\db\sync_state.db"
c = sqlite3.connect(p, timeout=5)
rows = c.execute("select category, count(*) from facts group by category").fetchall()
print("Fact categories:", rows)
dev = c.execute("select * from developer_profile").fetchall()
print("Developer profile:", dev)
prefs = c.execute("select * from preferences limit 10").fetchall()
print("Preferences:", prefs)
