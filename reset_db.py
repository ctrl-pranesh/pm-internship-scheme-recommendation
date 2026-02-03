import sqlite3

# Connect to database (creates users.db if not exists)
conn = sqlite3.connect("users.db")
c = conn.cursor()

# Delete old table if it exists
c.execute("DROP TABLE IF EXISTS users")

# Create a new table with fullname, username, and password
c.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

conn.commit()
conn.close()

print("✅ users.db has been reset with new schema (fullname, username, password).")
