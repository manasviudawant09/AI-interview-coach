from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey"

# MySQL Connection Function
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="manu@123",
        database="ai_interview_coach",
        autocommit=True,
        connection_timeout=5
    )

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            full_name = request.form["full_name"]
            email = request.form["email"]
            password = generate_password_hash(request.form["password"])
            field = request.form["field"]

            conn = get_db_connection()
            cur = conn.cursor()

            cur.execute(
                "INSERT INTO users (full_name, email, password, field) VALUES (%s, %s, %s, %s)",
                (full_name, email, password, field)
            )

            cur.close()
            conn.close()

            return redirect(url_for("login"))


        except Exception as e:
            return f"Error: {e}"
    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and check_password_hash(user[3], password):
            session["user_id"] = user[0]
            session["user_name"] = user[1]
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password")

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    # Get user details
    cur.execute("SELECT full_name, email, field FROM users WHERE id = %s", (session["user_id"],))
    user = cur.fetchone()

    # For now we simulate interview data
    total_interviews = 5
    average_score = 78

    if average_score >= 80:
        performance_level = "Excellent"
        improvement_message = "You are performing very well! Keep polishing advanced concepts."
    elif average_score >= 60:
        performance_level = "Good"
        improvement_message = "You are improving steadily. Focus on communication and clarity."
    else:
        performance_level = "Needs Improvement"
        improvement_message = "Practice more interviews and strengthen core concepts."

    stats = {
        "total_interviews": total_interviews,
        "average_score": average_score,
        "performance_level": performance_level,
        "improvement_message": improvement_message
    }

    cur.close()
    conn.close()

    return render_template("dashboard.html", user=user, stats=stats)


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
