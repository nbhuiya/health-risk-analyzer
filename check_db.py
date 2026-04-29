import sqlite3

conn = sqlite3.connect("health.db")
cur = conn.cursor()

cur.execute("PRAGMA table_info(records);")

columns = cur.fetchall()

for col in columns:
    print(col)

conn.close()