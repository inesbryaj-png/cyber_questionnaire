import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE questionnaires ADD COLUMN code TEXT")
    print("Colonne 'code' ajoutée avec succès.")
except Exception as e:
    print(e)

conn.commit()
conn.close()