import sqlite3
con = sqlite3.connect("investicore.db")
cols = con.execute("PRAGMA table_info(user)").fetchall()
print("Colunas:", [c[1] for c in cols])
rows = con.execute("SELECT * FROM user").fetchall()
for row in rows:
    print(row)
