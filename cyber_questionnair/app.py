import os
import random
import sqlite3
import string
import smtplib
import ssl
from email.message import EmailMessage
from werkzeug.security import generate_password_hash, check_password_hash  # type: ignore[import]
from functools import wraps
try:
    from flask import Flask, render_template, request, redirect, session, flash  # type: ignore[import]
except ImportError as exc:
    raise ImportError(
        "Flask is required to run this application. Install it with `pip install flask`."
    ) from exc

try:
    from flask_mail import Mail, Message  # type: ignore[import]
except ImportError:
    class Message:
        def __init__(self, subject="", recipients=None):
            self.subject = subject
            self.recipients = recipients or []
            self.body = ""

    class Mail:
        def __init__(self, app=None):
            self.app = app

        def send(self, msg):
            email_sender = self.app.config.get("MAIL_USERNAME")
            password = self.app.config.get("MAIL_PASSWORD")
            smtp_server = self.app.config.get("MAIL_SERVER", "smtp.gmail.com")
            smtp_port = self.app.config.get("MAIL_PORT", 587)
            use_tls = self.app.config.get("MAIL_USE_TLS", True)

            email_msg = EmailMessage()
            email_msg["Subject"] = msg.subject
            email_msg["From"] = email_sender
            email_msg["To"] = ", ".join(msg.recipients) if isinstance(msg.recipients, (list, tuple)) else msg.recipients
            email_msg.set_content(msg.body)

            context = ssl.create_default_context()
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                if use_tls:
                    server.starttls(context=context)
                server.login(email_sender, password)
                server.send_message(email_msg)

from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "colle-ta-cle-generee-ici")

def generer_code(length=8):
    characters = string.ascii_uppercase + string.digits
    return "".join(random.choice(characters) for _ in range(length))


def generate_code(length=8):
    return generer_code(length)


def login_required(f):

    @wraps(f)
    def decorated_function(*args, **kwargs):

        if "admin" not in session:
            return redirect("/admin/login")

        return f(*args, **kwargs)

    return decorated_function

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'bryaj.ines7@gmail.com'
app.config['MAIL_PASSWORD'] = 'riga yxlj xoij tfri'
app.config['MAIL_DEFAULT_SENDER'] = 'bryaj.ines7@gmail.com'

mail = Mail(app)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():

    sent = False

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        message = request.form["message"]

        msg = Message(
            subject=f"New Contact Message from {name}",
            recipients=[app.config['MAIL_USERNAME']]
        )

        msg.body = f"""
New message from the Contact page:

Name: {name}
Email: {email}

Message:
{message}
"""

        mail.send(msg)
        sent = True

    return render_template("contact.html", sent=sent)

@app.route("/dashboard")
@login_required
def dashboard():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM questionnaires")
    total_questionnaires = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM departments")
    total_departments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM employes")
    total_employees = cursor.fetchone()[0]

    cursor.execute("""
        SELECT AVG(r.score * 100.0 / r.total)
        FROM results r
        JOIN employes e ON r.employee_id = e.id
        WHERE r.total > 0
    """)
    row = cursor.fetchone()
    response_rate = round(row[0]) if row[0] is not None else 0

    conn.close()

    return render_template(
        "dashboard.html",
        total_questionnaires=total_questionnaires,
        total_employees=total_employees,
        total_departments=total_departments,
        response_rate=response_rate,
        admin_username=session["admin"]
    )


@app.route("/questionnaire")
def questionnaire():
    return render_template("questionnaire.html")

@app.route("/questionnaires")
@login_required
def questionnaires():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM questionnaires")

    questionnaires = cursor.fetchall()

    conn.close()

    return render_template(
        "questionnaires.html",
        questionnaires=questionnaires
    )


@app.route("/ajouter", methods=["GET", "POST"])
@login_required
def ajouter():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":

        nom = request.form["nom"]
        departement = request.form["departement"]
        code = generate_code()
        cursor.execute("""
            INSERT INTO questionnaires
            (nom, departement, nb_questions, statut, code)
            VALUES (?, ?, ?, ?, ?)
        """, (nom, departement, 0, "Actif", code))

        questionnaire_id = cursor.lastrowid

        conn.commit()
        conn.close()

        return redirect(f"/questionnaire/{questionnaire_id}/ajouter_question")

    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()

    print(departments)

    conn.close()

    return render_template(
        "ajouter_questionnaire.html", 
        questionnaire=None, 
        departments=departments
    )


@app.route("/supprimer/<int:id>", methods=["POST"])
@login_required
def supprimer(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM questionnaires WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    return redirect("/questionnaires")


@app.route("/modifier/<int:id>", methods=["GET", "POST"])
@login_required
def modifier(id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":

        nom = request.form["nom"]
        departement = request.form["departement"]
        nb_questions = request.form["nb_questions"]

        cursor.execute("""
            UPDATE questionnaires
            SET nom = ?, departement = ?, nb_questions = ?
            WHERE id = ?
        """, (nom, departement, nb_questions, id))

        conn.commit()
        conn.close()

        return redirect("/questionnaires")

    cursor.execute("SELECT * FROM questionnaires WHERE id = ?", (id,))
    questionnaire = cursor.fetchone()
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()
    conn.close()

    return render_template(
        "ajouter_questionnaire.html",
        questionnaire=questionnaire,
        departments=departments
    )

@app.route("/questionnaire/<int:id>/questions")
@login_required
def voir_questions(id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM questionnaires WHERE id = ?",
        (id,)
    )

    questionnaire = cursor.fetchone()

    cursor.execute(
        "SELECT * FROM questions WHERE questionnaire_id = ?",
        (id,)
    )

    questions = cursor.fetchall()

    questions_avec_choix = []

    for question in questions:

        cursor.execute(
            "SELECT * FROM choix WHERE question_id = ?",
            (question["id"],)
        )

        choix = cursor.fetchall()

        questions_avec_choix.append({
            "question": question,
            "choix": choix
        })

    conn.close()

    return render_template(
        "gestion_questions.html",
        questionnaire=questionnaire,
        questions=questions_avec_choix
    )


@app.route("/questionnaire/<int:id>/ajouter_question", methods=["GET", "POST"])
@login_required
def ajouter_question(id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    if request.method == "POST":

        texte_question = request.form["texte_question"]
        correct = request.form.getlist("correct")

        cursor.execute(
            "INSERT INTO questions (questionnaire_id, texte) VALUES (?, ?)",
            (id, texte_question)
        )

        question_id = cursor.lastrowid

        i = 1

        while True:

            texte_choix = request.form.get(f"choix_{i}")

            if texte_choix is None:
                break

            texte_choix = texte_choix.strip()

            if texte_choix:

                est_correct = 1 if str(i) in correct else 0

                cursor.execute(
                    """
                    INSERT INTO choix
                    (question_id, texte, est_correct)
                    VALUES (?, ?, ?)
                    """,
                    (question_id, texte_choix, est_correct)
                )

            i += 1

        cursor.execute("""
        UPDATE questionnaires
        SET nb_questions = (
            SELECT COUNT(*)
            FROM questions
            WHERE questionnaire_id = ?
        )
        WHERE id = ?
""", (id, id))

        conn.commit()
        conn.close()

        return redirect(f"/questionnaire/{id}/ajouter_question")

    cursor.execute(
        "SELECT * FROM questionnaires WHERE id = ?",
        (id,)
    )

    questionnaire = cursor.fetchone()

    conn.close()

    return render_template(
        "ajouter_question.html",
        questionnaire=questionnaire
    )

@app.route("/departments")
@login_required
def departments():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM departments ORDER BY name")

    departments = cursor.fetchall()

    conn.close()

    return render_template(
        "departments.html",
        departments=departments
    )

@app.route("/department/add", methods=["GET", "POST"])
@login_required
def add_department():

    if request.method == "POST":

        name = request.form["name"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO departments (name) VALUES (?)",
            (name,)
        )

        print(f"Department '{name}' added successfully.")

        conn.commit()
        conn.close()

        return redirect("/departments")

    return render_template("add_department.html")

@app.route("/employees")
@login_required
def employees():

    search = request.args.get("search", "")
    department = request.args.get("department", "")
    status = request.args.get("status", "")

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    query = "SELECT * FROM employes WHERE 1=1"
    params = []

    if search:
        query += """
            AND (
                nom LIKE ?
                OR prenom LIKE ?
                OR email LIKE ?
            )
        """
        value = f"%{search}%"
        params.extend([value, value, value])

    if department:
        query += " AND departement = ?"
        params.append(department)

    if status:
        query += " AND statut = ?"
        params.append(status)

    query += " ORDER BY nom"

    cursor.execute(query, params)
    employes = cursor.fetchall()

    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()

    conn.close()

    return render_template(
        "employees.html",
        employees=employes,
        departments=departments,
        search=search,
        department=department,
        status=status
    )

@app.route("/results")
@login_required
def results():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            results.id,
            employes.id AS employee_id,
            employes.nom,
            employes.prenom,
            employes.departement,
            COALESCE(questionnaires.nom, '(deleted questionnaire)') AS questionnaire,
            results.score,
            results.total,
            results.completed_at
        FROM results
        JOIN employes
            ON results.employee_id = employes.id
        LEFT JOIN questionnaires
            ON results.questionnaire_id = questionnaires.id
        ORDER BY results.completed_at DESC
    """)

    results = cursor.fetchall()

    conn.close()

    return render_template(
        "results.html",
        results=results
    )

@app.route("/employee/add", methods=["GET", "POST"])
@login_required
def add_employee():

    conn = sqlite3.connect("database.db", timeout=30)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":

        nom = request.form["nom"]
        prenom = request.form["prenom"]
        email = request.form["email"]
        departement = request.form["departement"]

        code = generer_code()
        statut = "Pending"

        cursor.execute("""
            INSERT INTO employes
            (nom, prenom, email, departement, code_acces, statut)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            nom,
            prenom,
            email,
            departement,
            code,
            statut
        ))

        conn.commit()
        conn.close()

        return redirect("/employees")
    
    cursor.execute("SELECT * FROM departments ORDER BY name")
    departments = cursor.fetchall()
    
    conn.close()

    return render_template("add_employee.html", departments=departments)

@app.route("/employee/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_employee(id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":

        nom = request.form["nom"]
        prenom = request.form["prenom"]
        email = request.form["email"]
        departement = request.form["departement"]

        cursor.execute("""
            UPDATE employes
            SET nom = ?, prenom = ?, email = ?, departement = ?
            WHERE id = ?
        """, (
            nom,
            prenom,
            email,
            departement,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/employees")

    cursor.execute("SELECT * FROM employes WHERE id = ?", (id,))
    employee = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )

@app.route("/employee/delete/<int:id>", methods=["POST"])
@login_required
def delete_employee(id):

    conn = sqlite3.connect("database.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM employes WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/employees")

@app.route("/employee/send/<int:id>")
@login_required
def send_employee(id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM employes WHERE id = ?",
        (id,)
    )

    employee = cursor.fetchone()

    msg = Message(
        subject="Cyber Awareness Assessment - CAC",
        recipients=[employee["email"]]
    )

    msg.body = f"""
Dear Mr/Ms {employee["prenom"]} {employee["nom"]},

You have been assigned a Cyber Awareness Assessment.

Department:
{employee["departement"]}

Access Code:
{employee["code_acces"]}

Open the following link:

http://127.0.0.1:5000/start

Enter your access code to begin the assessment.

Good luck!

CAC Information Security Team
"""

    mail.send(msg)

    cursor.execute("""
        UPDATE employes
        SET statut = 'Sent'
        WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/employees")


@app.route("/start", methods=["GET", "POST"])
def start():

    if request.method == "POST":

        code = request.form["code"]

        conn = sqlite3.connect("database.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM employes WHERE code_acces = ?",
            (code,)
        )

        employee = cursor.fetchone()

        conn.close()

        if employee:
            if employee["statut"] == "Completed":
                return render_template("code_already_used.html")
            return redirect(f"/assessment/{employee['id']}")
        else:
            return render_template("invalid_code.html")

    return render_template("start.html")

@app.route("/assessment/<int:employee_id>", methods=["GET", "POST"])
def assessment(employee_id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM employes WHERE id = ?",
        (employee_id,)
    )
    employee = cursor.fetchone()

    cursor.execute("""
        SELECT * FROM questionnaires
        WHERE departement = ?
        LIMIT 1
    """, (employee["departement"],))
    questionnaire = cursor.fetchone()

    if questionnaire is None:
        conn.close()
        return render_template("no_questionnaire.html")

    cursor.execute(
        "SELECT * FROM questions WHERE questionnaire_id = ?",
        (questionnaire["id"],)
    )
    questions = cursor.fetchall()

    questions_avec_choix = []
    for question in questions:
        cursor.execute(
            "SELECT * FROM choix WHERE question_id = ?",
            (question["id"],)
        )
        choix = cursor.fetchall()
        questions_avec_choix.append({"question": question, "choix": choix})

    if request.method == "POST":

        score = 0
        total = len(questions_avec_choix)

        for item in questions_avec_choix:
            question_id = item["question"]["id"]
            champ = f"question{question_id}"
            choix_id_soumis = request.form.getlist(champ)

            cursor.execute(
                "SELECT id FROM choix WHERE question_id = ? AND est_correct = 1",
                (question_id,)
            )

            bonnes_reponses = {
                str(row["id"])
                for row in cursor.fetchall()
            }

            reponses_utilisateur = set(choix_id_soumis)

            if reponses_utilisateur == bonnes_reponses:
                score += 1

        cursor.execute(
            """
            INSERT INTO results (employee_id, questionnaire_id, score, total, completed_at)
            VALUES (?, ?, ?, ?, datetime('now'))
            """,
            (employee_id, questionnaire["id"], score, total)
        )

        cursor.execute(
            "UPDATE employes SET statut = 'Completed' WHERE id = ?",
            (employee_id,)
        )

        conn.commit()
        conn.close()

        return render_template("result.html", score=score, total=total)

    conn.close()

    return render_template(
        "assessment.html",
        questionnaire=questionnaire,
        questions=questions_avec_choix
    )

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        import os
        print("DATABASE:", os.path.abspath("database.db"))

        conn = sqlite3.connect("database.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM admins
            WHERE username = ? 
        """, (username, ))

        admin = cursor.fetchone()

        print(admin)
        print(password)

        if admin:
            print(admin["password"])
            print(check_password_hash(admin["password"], password))

        conn.close()

        if admin and check_password_hash(admin["password"], password):

            session["admin"] = admin["username"]

            return redirect("/dashboard")

        else:

            return render_template(
                "admin_login.html",
                error="Invalid username or password."
            )

    return render_template("admin_login.html", error=None)

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/admin/login")

@app.route("/department/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_department(id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]

        cursor.execute(
            "UPDATE departments SET name = ? WHERE id = ?",
            (name, id)
        )

        conn.commit()
        conn.close()

        return redirect("/departments")

    cursor.execute(
        "SELECT * FROM departments WHERE id = ?",
        (id,)
    )

    department = cursor.fetchone()

    conn.close()

    return render_template(
        "add_department.html",
        department=department
    )

@app.route("/department/delete/<int:id>", methods=["POST"])
@login_required
def delete_department(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM departments WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    return redirect("/departments")

@app.route("/employees/send-all")
@login_required
def send_all_employees():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employes WHERE statut = 'Pending'")
    employees_pending = cursor.fetchall()

    for employee in employees_pending:

        msg = Message(
            subject="Cyber Awareness Assessment - CAC",
            recipients=[employee["email"]]
        )

        msg.body = f"""
Hello {employee["prenom"]} {employee["nom"]},

You have been assigned a Cyber Awareness Assessment.

Department:
{employee["departement"]}

Access Code:
{employee["code_acces"]}

Open the following link:

http://127.0.0.1:5000/start

Enter your access code to begin the assessment.

Good luck!

CAC Cyber Awareness Platform
"""

        mail.send(msg)

        cursor.execute(
            "UPDATE employes SET statut = 'Sent' WHERE id = ?",
            (employee["id"],)
        )

    conn.commit()
    conn.close()

    return redirect("/employees")

@app.route("/statistics")
@login_required
def statistics():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT d.name AS departement,
               COALESCE(AVG(r.score * 100.0 / r.total), 0) AS avg_rate
        FROM departments d
        LEFT JOIN employes e ON e.departement = d.name
        LEFT JOIN results r ON r.employee_id = e.id AND r.total > 0
        GROUP BY d.name
        ORDER BY d.name
    """)
    dept_rows = cursor.fetchall()
    dept_labels = [row["departement"] for row in dept_rows]
    dept_rates = [round(row["avg_rate"]) for row in dept_rows]

    cursor.execute("SELECT statut, COUNT(*) as total FROM employes GROUP BY statut")
    status_rows = cursor.fetchall()
    status_labels = [row["statut"] for row in status_rows]
    status_counts = [row["total"] for row in status_rows]

    cursor.execute("""
        SELECT q.nom, q.departement,
               COALESCE(AVG(r.score * 100.0 / r.total), 0) AS avg_rate,
               COUNT(r.id) AS attempts
        FROM questionnaires q
        LEFT JOIN results r
            ON r.questionnaire_id = q.id
            AND r.total > 0
            AND r.employee_id IN (SELECT id FROM employes)
        GROUP BY q.id
        ORDER BY q.nom
    """)
    questionnaire_stats = cursor.fetchall()

    conn.close()

    return render_template(
        "statistics.html",
        dept_labels=dept_labels,
        dept_rates=dept_rates,
        status_labels=status_labels,
        status_counts=status_counts,
        questionnaire_stats=questionnaire_stats,
    )

@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    message = None
    message_type = None

    if request.method == "POST":

        form_action = request.form.get("form_action")

        if form_action == "change_password":

            current_password = request.form["current_password"]
            new_password = request.form["new_password"]
            confirm_password = request.form["confirm_password"]

            cursor.execute(
                "SELECT * FROM admins WHERE username = ?",
                (session["admin"],)
            )
            admin = cursor.fetchone()

            if not check_password_hash(admin["password"], current_password):
                message = "Current password is incorrect."
                message_type = "danger"

            elif new_password != confirm_password:
                message = "New password and confirmation do not match."
                message_type = "danger"

            elif len(new_password) < 6:
                message = "New password must be at least 6 characters long."
                message_type = "danger"

            else:
                new_hash = generate_password_hash(new_password)
                cursor.execute(
                    "UPDATE admins SET password = ? WHERE username = ?",
                    (new_hash, session["admin"])
                )
                conn.commit()
                message = "Password updated successfully."
                message_type = "success"

        elif form_action == "update_threshold":

            new_threshold = request.form.get("training_threshold")

            try:
                new_threshold = int(new_threshold)
                if new_threshold < 1 or new_threshold > 100:
                    raise ValueError
            except (ValueError, TypeError):
                message = "Threshold must be a number between 1 and 100."
                message_type = "danger"
            else:
                cursor.execute(
                    "UPDATE app_settings SET training_threshold = ? WHERE id = 1"
                    , (new_threshold,)
                )
                conn.commit()
                message = f"Training threshold updated to {new_threshold}%."
                message_type = "success"

    cursor.execute(
        "SELECT * FROM admins WHERE username = ?",
        (session["admin"],)
    )
    admin = cursor.fetchone()

    cursor.execute("SELECT training_threshold FROM app_settings WHERE id = 1")
    current_threshold = cursor.fetchone()["training_threshold"]

    conn.close()

    return render_template(
        "settings.html",
        admin=admin,
        current_threshold=current_threshold,
        message=message,
        message_type=message_type
    )
@app.route("/admins")
@login_required
def admins():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM admins
        ORDER BY username
    """)

    admins = cursor.fetchall()

    conn.close()

    return render_template(
        "admins.html",
        admins=admins
    )

@app.route("/admin/add", methods=["GET", "POST"])
@login_required
def add_admin():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO admins
            (username, email, password, role)
            VALUES (?, ?, ?, ?)
        """, (
            username,
            email,
            password,
            role
        ))

        conn.commit()
        conn.close()

        return redirect("/admins")

    conn.close()

    return render_template("add_admin.html")

@app.route("/admin/delete/<int:id>", methods=["POST"])
@login_required
def delete_admin(id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM admins WHERE id = ?",
        (id,)
    )
    admin = cursor.fetchone()

    if not admin:
        conn.close()
        return redirect("/admins")

    cursor.execute("""
        SELECT COUNT(*) FROM admins
        WHERE role = 'Super Admin'
    """)
    super_admins = cursor.fetchone()[0]

    if admin["role"] == "Super Admin" and super_admins == 1:
        conn.close()
        flash("You cannot delete the last Super Admin.", "danger")
        return redirect("/admins")

    if admin["username"] == session.get("admin"):
        conn.close()
        flash("You cannot delete your own account.", "danger")
        return redirect("/admins")

    cursor.execute(
        "DELETE FROM admins WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admins")

@app.route("/admin/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_admin(id):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT role FROM admins WHERE username = ?",
        (session["admin"],)
    )

    current_admin = cursor.fetchone()

    if current_admin["role"] != "Super Admin":
        conn.close()
        flash("Access denied. Only Super Admins can edit admin accounts.", "danger")
        return redirect("/admins")

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        role = request.form["role"]

        cursor.execute("""
            UPDATE admins
            SET username = ?, email = ?, role = ?
            WHERE id = ?
        """, (
            username,
            email,
            role,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/admins")

    cursor.execute(
        "SELECT * FROM admins WHERE id = ?",
        (id,)
    )

    admin = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_admin.html",
        admin=admin
    )

@app.route("/training-needed")
@login_required
def training_needed():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT training_threshold FROM app_settings WHERE id = 1")
    threshold = cursor.fetchone()["training_threshold"]

    cursor.execute("""
        SELECT
            employes.id, employes.nom, employes.prenom,
            employes.email, employes.departement,
            results.score, results.total, results.completed_at,
            ROUND(results.score * 100.0 / results.total) AS pourcentage
        FROM results
        JOIN employes ON results.employee_id = employes.id
        WHERE results.total > 0
        AND (results.score * 100.0 / results.total) < ?
        ORDER BY pourcentage ASC
    """, (threshold,))

    employees_a_former = cursor.fetchall()

    conn.close()

    return render_template(
        "training_needed.html",
        employees=employees_a_former,
        threshold=threshold
    )

if __name__ == "__main__":
    app.run(debug=True)