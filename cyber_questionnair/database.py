import sqlite3

conn = sqlite3.connect("database.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS questionnaires (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    nom TEXT NOT NULL,

    departement TEXT NOT NULL,

    nb_questions INTEGER NOT NULL,

    statut TEXT NOT NULL

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT UNIQUE NOT NULL

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS employes (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    nom TEXT NOT NULL,

    prenom TEXT NOT NULL,

    email TEXT UNIQUE NOT NULL,

    departement TEXT NOT NULL,
               
    code_acces TEXT,
               
    statut TEXT DEFAULT 'Pending'

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS results (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    employee_id INTEGER NOT NULL,

    questionnaire_id INTEGER NOT NULL,

    score INTEGER DEFAULT 0,

    total INTEGER DEFAULT 0,

    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(employee_id) REFERENCES employes(id),

    FOREIGN KEY(questionnaire_id) REFERENCES questionnaires(id)

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    questionnaire_id INTEGER NOT NULL,

    texte TEXT NOT NULL,

    FOREIGN KEY(questionnaire_id)
        REFERENCES questionnaires(id)

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS choix (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    question_id INTEGER NOT NULL,

    texte TEXT NOT NULL,

    est_correct INTEGER DEFAULT 0,

    FOREIGN KEY(question_id)
        REFERENCES questions(id)

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS admins (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT UNIQUE NOT NULL,

    password TEXT NOT NULL

)
""")

conn.commit()

conn.close()

print("✅ Base de données créée avec succès.")