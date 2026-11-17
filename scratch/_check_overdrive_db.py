import sqlite3
p = r"D:\AI\Projects\antigravity-overdrive-sync\db\sync_state.db"
c = sqlite3.connect(p, timeout=5)
print("Tables in overdrive sync:", [r[0] for r in c.execute("select name from sqlite_master where type='table'").fetchall()])
for t in ["facts", "playbooks", "memory_notes", "conversations"]:
    try:
        cnt = c.execute(f"select count(*) from {t}").fetchone()[0]
        print(f"Table '{t}': {cnt} rows")
        sample = c.execute(f"select * from {t} limit 3").fetchall()
        for s in sample:
            print("   ->", str(s)[:150])
    except Exception as e:
        print(f"Table '{t}' err: {e}")
