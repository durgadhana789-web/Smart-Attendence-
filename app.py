from flask import Flask, render_template, request, redirect, url_for, flash, session
from utils.qr_utils import generate_qr_code, decode_qr_code
import os

app = Flask(__name__)
app.secret_key = "secret123"

# Create QR codes folder if not exists
if not os.path.exists("static/qr_codes"):
    os.makedirs("static/qr_codes")

# In-memory "database" for demo
users = {
    "student": {},
    "teacher": {}
}

# ---------------- Home / Login ----------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        role = request.form.get("role")
        username = request.form.get("username")
        password = request.form.get("password")
        
        if role in users and username in users[role] and users[role][username] == password:
            session["role"] = role
            session["username"] = username
            if role == "student":
                return redirect(url_for("student_dashboard"))
            else:
                return redirect(url_for("teacher_dashboard"))
        else:
            flash("Invalid login! Please register first.")
            return redirect(url_for("index"))
    
    return render_template("index.html")

# ---------------- Register ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        role = request.form.get("role")
        username = request.form.get("username")
        password = request.form.get("password")
        
        if username in users[role]:
            flash(f"{role.capitalize()} username already exists!")
            return redirect(url_for("register"))
        
        users[role][username] = password
        flash(f"{role.capitalize()} registered successfully! You can login now.")
        return redirect(url_for("index"))
    
    return render_template("register.html")

# ---------------- Student Routes ----------------
@app.route("/student")
def student_dashboard():
    if "role" in session and session["role"] == "student":
        return render_template("student_dashboard.html", username=session.get("username"))
    flash("Please login as student first.")
    return redirect(url_for("index"))

@app.route("/student/scan_qr", methods=["POST"])
def student_scan_qr():
    if "role" not in session or session["role"] != "student":
        flash("Login as student first!")
        return redirect(url_for("index"))
    
    qr_file = request.files["qr_file"]
    filepath = os.path.join("static/qr_codes", qr_file.filename)
    qr_file.save(filepath)
    data = decode_qr_code(filepath)
    if data:
        flash(f"Attendance marked for {data}")
    else:
        flash("Invalid QR code!")
    
    return redirect(url_for("student_dashboard"))

# ---------------- Teacher Routes ----------------
@app.route("/teacher")
def teacher_dashboard():
    if "role" in session and session["role"] == "teacher":
        return render_template("teacher_dashboard.html", username=session.get("username"))
    flash("Please login as teacher first.")
    return redirect(url_for("index"))

@app.route("/teacher/generate_qr", methods=["POST"])
def teacher_generate_qr():
    if "role" not in session or session["role"] != "teacher":
        flash("Login as teacher first!")
        return redirect(url_for("index"))
    
    student_name = request.form.get("student_name")
    filename = os.path.join("static/qr_codes", f"{student_name}.png")
    generate_qr_code(student_name, filename)
    flash(f"QR code generated for {student_name}")
    return redirect(url_for("teacher_dashboard"))

# ---------------- Logout ----------------
@app.route("/logout")
def logout():
    session.pop("role", None)
    session.pop("username", None)
    flash("Logged out successfully.")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
