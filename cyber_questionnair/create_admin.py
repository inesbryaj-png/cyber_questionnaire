import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
INSERT INTO admins (username, password)
VALUES (?, ?)
""", (
    "admin",
    "admin123"
))

conn.commit()
conn.close()

print("Admin created successfully.")