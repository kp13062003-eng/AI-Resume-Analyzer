# ----------------------------
# IMPORTS
# ----------------------------

import os
import json
import smtplib
import hashlib

from email.message import EmailMessage

from dotenv import load_dotenv

# Load environment variables before importing project modules
load_dotenv()

from flask import Flask, render_template, request, redirect, session, flash, url_for
from itsdangerous import URLSafeTimedSerializer, BadSignature
from werkzeug.security import generate_password_hash, check_password_hash

import PyPDF2
import docx

from db import get_connection
from ai import analyze_resume

# ----------------------------
# FLASK CONFIGURATION
# ----------------------------

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("Set FLASK_SECRET_KEY before running the app.")

serializer = URLSafeTimedSerializer(app.secret_key)

# ----------------------------
# EMAIL HELPER FUNCTION
# ----------------------------

def send_reset_email(email, reset_link):

    msg = EmailMessage()

    msg["Subject"] = "AI Resume Analyzer - Password Reset"
    msg["From"] = os.environ["SMTP_EMAIL"]
    msg["To"] = email

    msg.set_content(
        f"Click the link to reset your password:\n\n{reset_link}"
    )

    with smtplib.SMTP(
        os.environ["SMTP_HOST"],
        int(os.environ["SMTP_PORT"]),
        timeout=20
    ) as smtp:

        smtp.ehlo()
        smtp.starttls()
        smtp.ehlo()

        smtp.login(
            os.environ["SMTP_EMAIL"],
            os.environ["SMTP_PASSWORD"]
        )

        smtp.send_message(msg)

# ----------------------------
# PASSWORD TOKEN HELPER
# ----------------------------

def password_fingerprint(password_hash):
    return hashlib.sha256(password_hash.encode()).hexdigest()

# ----------------------------
# HOME PAGE
# ----------------------------

@app.route("/")
def home():

    if "user" in session:
        return redirect("/dashboard")

    return redirect("/login")

# ----------------------------
# SIGNUP
# ----------------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        fullname = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not fullname or not email:
            flash("Name and email are required.", "error")
            return redirect("/signup")

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
            return redirect("/signup")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect("/signup")

        connection = get_connection()

        try:
            with connection.cursor() as cursor:

                cursor.execute(
                    "SELECT id FROM users WHERE email = %s",
                    (email,)
                )

                existing_user = cursor.fetchone()

                if existing_user:
                    flash("Email already registered.", "error")
                    return redirect("/signup")

                hashed_password = generate_password_hash(password)

                cursor.execute(
                    """
                    INSERT INTO users (fullname, email, password)
                    VALUES (%s, %s, %s)
                    """,
                    (fullname, email, hashed_password)
                )

                connection.commit()

        except Exception:
            connection.rollback()
            app.logger.exception("Signup failed")
            flash("Registration failed. Please try again.", "error")
            return redirect("/signup")

        finally:
            connection.close()

        flash("Registration Successful!", "success")
        return redirect("/login")

    return render_template("signup.html")

# ----------------------------
# LOGIN
# ----------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_connection()

        try:
            with connection.cursor() as cursor:

                cursor.execute(
                    "SELECT * FROM users WHERE email = %s",
                    (email,)
                )

                user = cursor.fetchone()

        finally:
            connection.close()

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["user"] = user["email"]
            session["user_id"] = user["id"]
            session["user_name"] = user["fullname"]

            return redirect("/dashboard")

        flash("Invalid email or password.", "error")

    return render_template("login.html")

# ----------------------------
# DASHBOARD
# ----------------------------

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if "user" not in session:
        return redirect("/login")

    result = None

    if request.method == "POST":

        user_goal = request.form.get("role", "").strip()
        resume_text = request.form.get("resume", "").strip()

        file = request.files.get("file")

        # File Handling
        if file and file.filename != "":

            filename = file.filename.lower()

            # PDF File
            if filename.endswith(".pdf"):

                try:
                    pdf_reader = PyPDF2.PdfReader(file)

                    text = ""

                    for page in pdf_reader.pages:
                        text += page.extract_text() or ""

                    resume_text = text

                except Exception:
                    result = {
                        "error": "Unable to extract text from PDF."
                    }

            # DOCX File
            elif filename.endswith(".docx"):

                try:
                    doc = docx.Document(file)

                    text = ""

                    for para in doc.paragraphs:
                        text += para.text + "\n"

                    resume_text = text

                except Exception:
                    result = {
                        "error": "Unable to extract text from DOCX."
                    }

            else:
                result = {
                    "error": "Only PDF and DOCX files are allowed."
                }

        # Validate Inputs
        if result is None:

            if not resume_text.strip():
                result = {
                    "error": "Please upload or paste a readable resume."
                }

            elif not user_goal:
                result = {
                    "error": "Please enter your desired job role."
                }

            else:

                # STEP 1: AI Resume Analysis
                try:
                    result = analyze_resume(resume_text, user_goal)

                    # Check AI Analysis Result
                    if not isinstance(result, dict) or result.get("error"):
                        raise ValueError("AI analysis failed")

                    # STEP 2: Save Analysis in MySQL
                    connection = get_connection()

                    try:
                        with connection.cursor() as cursor:

                            cursor.execute(
                                "SELECT id FROM users WHERE email = %s",
                                (session["user"],)
                            )

                            user = cursor.fetchone()

                            if user is None:
                                raise ValueError("User not found")

                            cursor.execute(
                                """
                                INSERT INTO reports
                                (user_id, resume_text, result)
                                VALUES (%s, %s, %s)
                                """,
                                (
                                    user["id"],
                                    resume_text,
                                    json.dumps(result)
                                )
                            )

                            connection.commit()

                    except Exception:
                        connection.rollback()
                        raise

                    finally:
                        connection.close()

                except Exception:
                    result = {
                        "error": "Resume analysis or saving failed."
                    }

    return render_template(
        "dashboard.html",
        user=session.get("user_name") or session["user"],
        result=result
    )

# ----------------------------
# HISTORY
# ----------------------------

@app.route("/history")
def history():

    if "user_id" not in session:
        return redirect("/login")

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT id, resume_text, result
                FROM reports
                WHERE user_id = %s
                ORDER BY id DESC
                """,
                (session["user_id"],)
            )

            reports = cursor.fetchall()

        for report in reports:
            if isinstance(report["result"], str):
                report["result"] = json.loads(report["result"])

        return render_template(
            "history.html",
            reports=reports
        )

    except Exception:
        app.logger.exception("Failed to load history")
        flash("Unable to load analysis history.", "error")
        return render_template(
            "history.html",
            reports=[]
        )

    finally:
        if connection is not None:
            connection.close()

# ----------------------------
# FORGOT PASSWORD
# ----------------------------

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()

        connection = get_connection()

        try:
            with connection.cursor() as cursor:

                cursor.execute(
                    "SELECT id, password FROM users WHERE email = %s",
                    (email,)
                )

                user = cursor.fetchone()

        finally:
            connection.close()

        if user:

            token = serializer.dumps(
                {
                    "id": user["id"],
                    "fingerprint": password_fingerprint(user["password"])
                },
                salt="password-reset"
            )

            reset_link = url_for(
                "reset_password",
                token=token,
                _external=True
            )

            try:
                send_reset_email(email, reset_link)

            except Exception:
                app.logger.exception("Password reset email failed")

        flash(
            "If this email is registered, a reset link will be sent.",
            "success"
        )

        return redirect("/forgot-password")

    return render_template("forgot_password.html")

# ----------------------------
# RESET PASSWORD
# ----------------------------

@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):

    try:
        data = serializer.loads(
            token,
            salt="password-reset",
            max_age=900
        )

    except BadSignature:
        return "Invalid or expired reset link.", 400

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT id, password FROM users WHERE id = %s",
                (data["id"],)
            )

            user = cursor.fetchone()

            if not user:
                return "Invalid reset link.", 400

            if password_fingerprint(user["password"]) != data["fingerprint"]:
                return "Reset link is no longer valid.", 400

            if request.method == "POST":

                password = request.form.get("password", "")
                confirm = request.form.get("confirm_password", "")

                if len(password) < 12:
                    flash("Password must contain at least 12 characters.", "error")

                elif password != confirm:
                    flash("Passwords do not match.", "error")

                else:
                    hashed = generate_password_hash(password)

                    cursor.execute(
                        """
                        UPDATE users
                        SET password = %s
                        WHERE id = %s AND password = %s
                        """,
                        (hashed, user["id"], user["password"])
                    )

                    if cursor.rowcount != 1:
                        connection.rollback()
                        return "Reset link is no longer valid.", 400

                    connection.commit()

                    flash("Password reset successful!", "success")
                    return redirect("/login")

    finally:
        connection.close()

    return render_template("reset_password.html")

# ----------------------------
# LOGOUT
# ----------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

# ----------------------------
# RUN APPLICATION
# ----------------------------

if __name__ == "__main__":
    app.run(debug=True)