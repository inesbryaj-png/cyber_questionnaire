import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM admins")
admins = cursor.fetchall()

print("Admins existants :", admins)

conn.close()