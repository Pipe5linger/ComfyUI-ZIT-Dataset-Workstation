import sqlite3
c = sqlite3.connect("db/sync_state.db", timeout=5)
print("Tables:", [r[0] for r in c.execute("select name from sqlite_master where type='table'").fetchall()])
for t in ["facts", "memory", "user_profile", "telemetry"]:
    try:
        cnt = c.execute(f"select count(*) from {t}").fetchone()[0]
        print(f"Table '{t}': {cnt} rows")
    except Exception:
        pass
