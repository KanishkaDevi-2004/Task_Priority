from flask import Flask, render_template, request, redirect, session, url_for, jsonify
import sqlite3
from priority_nlp import analyze_priority
from functools import wraps

app = Flask(__name__)
app.secret_key = "your-secret-key-change-in-production"

# ---------------- DB ----------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            description TEXT,
            priority TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Create default admin user
    db.execute(
        "INSERT OR IGNORE INTO users(username, password) VALUES (?,?)",
        ("admin", "admin123")
    )

    db.commit()
    db.close()

# ---------------- AUTH DECORATOR ----------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# ---------------- ROUTES ----------------

@app.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        db.close()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    error = None
    success = None
    
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        if len(password) < 6:
            error = "Password must be at least 6 characters"
        else:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO users(username, password) VALUES (?,?)",
                    (username, password)
                )
                db.commit()
                success = "Account created! Please login."
            except sqlite3.IntegrityError:
                error = "Username already exists"
            finally:
                db.close()

    return render_template("register.html", error=error, success=success)

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    tasks = db.execute(
        "SELECT * FROM tasks WHERE user_id=? ORDER BY created_at DESC",
        (session["user_id"],)
    ).fetchall()
    db.close()

    return render_template("dashboard.html", 
                         username=session["username"], 
                         tasks=tasks)

@app.route("/add_task", methods=["POST"])
@login_required
def add_task():
    title = request.form.get("title")
    description = request.form.get("description")

    if not title or not description:
        return redirect(url_for("dashboard"))

    # Analyze priority using NLP
    priority = analyze_priority(description)

    db = get_db()
    db.execute(
        "INSERT INTO tasks(user_id, title, description, priority) VALUES (?,?,?,?)",
        (session["user_id"], title, description, priority)
    )
    db.commit()
    db.close()

    return redirect(url_for("dashboard"))

@app.route("/task/<int:task_id>")
@login_required
def get_task(task_id):
    db = get_db()
    task = db.execute(
        "SELECT * FROM tasks WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    ).fetchone()
    db.close()

    if task:
        return jsonify({
            "id": task["id"],
            "title": task["title"],
            "description": task["description"],
            "priority": task["priority"],
            "status": task["status"]
        })
    return jsonify({"error": "Task not found"}), 404

@app.route("/toggle_status/<int:task_id>", methods=["POST"])
@login_required
def toggle_status(task_id):
    db = get_db()
    task = db.execute(
        "SELECT status FROM tasks WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    ).fetchone()

    if task:
        new_status = "Completed" if task["status"] == "Pending" else "Pending"
        db.execute(
            "UPDATE tasks SET status=? WHERE id=?",
            (new_status, task_id)
        )
        db.commit()
        db.close()
        return jsonify({"success": True, "status": new_status})
    
    db.close()
    return jsonify({"error": "Task not found"}), 404

@app.route("/delete_task/<int:task_id>", methods=["POST"])
@login_required
def delete_task(task_id):
    db = get_db()
    db.execute(
        "DELETE FROM tasks WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    )
    db.commit()
    db.close()
    return jsonify({"success": True})

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- RUN ----------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)