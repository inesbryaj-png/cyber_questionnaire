import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(results)")
colonnes = cursor.fetchall()

print("Colonnes de la table 'results' :")
for col in colonnes:
    print("-", col[1], "(" + col[2] + ")")

conn.close()