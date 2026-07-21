import sqlite3

conn = sqlite3.connect("database.db")

cursor = conn.cursor()

cursor.execute("""
INSERT INTO questionnaires (nom, departement, nb_questions, statut)
VALUES (?, ?, ?, ?)
""", (
    "Sensibilisation au Phishing",
    "Informatique",
    10,
    "Actif"
))

conn.commit()

conn.close()

print("Questionnaire successfully added !")