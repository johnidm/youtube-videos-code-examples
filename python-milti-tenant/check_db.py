import sqlite3
 
rows = sqlite3.connect("data/app.db").execute("SELECT tenant_id, id, title FROM tasks").fetchall()
for row in rows:
    print(row)