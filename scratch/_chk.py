import sqlite3
c=sqlite3.connect("data/curation_manifest.db",timeout=5)
print(c.execute("select tier,count(*) from golden_champions group by tier").fetchall())
print(c.execute("select name from sqlite_master where type='table'").fetchall())
try: print(c.execute("select slot_id,substr(filename,1,30) from slot_locks where filename like 'T4%' limit 30").fetchall())
except Exception as e: print(e)
