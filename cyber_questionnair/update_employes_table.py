import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

try:
    cursor.execute("""
        ALTER TABLE employes
        ADD COLUMN code_acces TEXT
    """)
    print("✅ Colonne code_acces ajoutée.")
except:
    print("⚠️ La colonne code_acces existe déjà.")

try:
    cursor.execute("""
        ALTER TABLE employes
        ADD COLUMN statut TEXT DEFAULT 'Pending'
    """)
    print("✅ Colonne statut ajoutée.")
except:
    print("⚠️ La colonne statut existe déjà.")

conn.commit()
conn.close()

print("Migration terminée.")