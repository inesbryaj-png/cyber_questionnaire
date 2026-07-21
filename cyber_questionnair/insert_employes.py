import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
INSERT INTO employes
(nom, prenom, email, departement, code_acces, statut)
VALUES (?, ?, ?, ?, ?, ?)
""", (
    "El Alaoui",
    "Ahmed",
    "ahmed.elalaoui@cac.ma",
    "Finance",
    "ABC123",
    "Pending"
))

conn.commit()
conn.close()

print("Employee added successfully.")