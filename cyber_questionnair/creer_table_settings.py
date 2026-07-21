import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS app_settings (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    training_threshold INTEGER NOT NULL DEFAULT 80
)
""")

cursor.execute("SELECT COUNT(*) FROM app_settings")
if cursor.fetchone()[0] == 0:
    cursor.execute("INSERT INTO app_settings (id, training_threshold) VALUES (1, 80)")

conn.commit()
conn.close()
print("Table app_settings prête, seuil par défaut : 80%")