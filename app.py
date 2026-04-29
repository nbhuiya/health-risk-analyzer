from flask import Flask, render_template, request, redirect, session
import sqlite3
from model_service import predict_heart_risk
from database import init_db

app = Flask(__name__)
app.secret_key = "secret123"
app.config["SESSION_PERMANENT"] = True

init_db()


# -----------------------------
# DB CONNECTION
# -----------------------------
def get_db():
    return sqlite3.connect("health.db")


# -----------------------------
# HOME → STEP 1
# -----------------------------
@app.route("/")
def index():
    if not session.get("user_id"):
        return redirect("/login")

    return render_template("personal.html")


# -----------------------------
# STEP 2
# -----------------------------
@app.route("/step2", methods=["POST"])
def step2():
    session["person_name"] = request.form.get("person_name")
    session["sex"] = request.form.get("Sex")
    session["age_category"] = request.form.get("Age_Category")

    return render_template("form.html")


# -----------------------------
# LOGIN
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT id, password FROM users WHERE email = ?", (email,))
        user = cur.fetchone()

        if user and user[1] == password:
            session.clear()
            session["user_id"] = user[0]
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


# -----------------------------
# REGISTER
# -----------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        if cur.fetchone():
            return render_template("register.html", error="User already exists")

        cur.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
        conn.commit()

        return redirect("/login")

    return render_template("register.html")


# -----------------------------
# LOGOUT
# -----------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# -----------------------------
# SUBMIT
# -----------------------------
@app.route("/submit", methods=["POST"])
def submit():
    user_id = session.get("user_id")

    if not user_id:
        return redirect("/login")

    # ✅ CORRECT SESSION KEYS
    person_name = session.get("person_name")
    sex = session.get("sex")
    age_cat = session.get("age_category")

    # FORM DATA
    exercise = request.form.get("Exercise")
    checkup = request.form.get("Checkup")
    smoking = request.form.get("Smoking_History")
    alcohol = request.form.get("Alcohol_Consumption")

    height_value = float(request.form.get("Height_value", 0))
    weight_value = float(request.form.get("Weight_value", 0))

    height_unit = request.form.get("height_unit")
    weight_unit = request.form.get("weight_unit")


    # Height conversion
    if height_unit == "ft":
        height_cm = height_value * 30.48
    else:
        height_cm = height_value


    # Weight conversion
    if weight_unit == "lbs":
        weight_kg = weight_value * 0.453592
    else:
        weight_kg = weight_value

    fruit = float(request.form.get("Fruit_Consumption", 0))
    green = float(request.form.get("Green_Vegetables_Consumption", 0))
    fried = float(request.form.get("Fried_Food_Consumption", 0))

    # BMI
    bmi = weight_kg / ((height_cm / 100) ** 2) if height_cm > 0 else 0

    # MODEL INPUT
    input_dict = {
        "Checkup": checkup,
        "Exercise": exercise,
        "Sex": sex,
        "Age_Category": age_cat,
        "Height_(cm)": height_cm,
        "Weight_(kg)": weight_kg,
        "BMI": bmi,
        "Smoking_History": smoking,
        "Alcohol_Consumption": alcohol,
        "Fruit_Consumption": fruit,
        "Green_Vegetables_Consumption": green,
        "Fried_Food_Consumption": fried,
    }


    heart_risk, heart_level, factors, advice_points = predict_heart_risk(input_dict)

    # DOCTOR MESSAGE
    if heart_level == "High risk":
        consult_msg = "Consult a doctor immediately."
    elif heart_level == "Medium risk":
        consult_msg = "Regular checkups recommended."
    else:
        consult_msg = "Maintain your healthy lifestyle."

    # SAVE TO DB
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO records (
        user_id,
        person_name,
        age_category,
        bmi,
        exercise,
        smoking,
        alcohol,
        fruit,
        green,
        fried,
        heart_risk,
        heart_level
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        person_name,
        age_cat,
        bmi,
        exercise,
        smoking,
        alcohol,
        fruit,
        green,
        fried,
        heart_risk,
        heart_level
    ))

    conn.commit()

    # CLEAR SESSION STEP DATA
    session.pop("person_name", None)
    session.pop("sex", None)
    session.pop("age_category", None)

    return render_template(
        "result.html",
        heart_risk=heart_risk,
        heart_level=heart_level,
        risk_percent=round(heart_risk * 100, 1),
        risk_factors=factors,
        advice_points=advice_points,
        consult_msg=consult_msg,
        age_category=age_cat,
        bmi=bmi,
        exercise=exercise,
        smoking=smoking,
        alcohol=alcohol,
        fruit=fruit,
        green=green,
        fried=fried,
    )


# -----------------------------
# HISTORY
# -----------------------------
@app.route("/history")
def history():
    user_id = session.get("user_id")

    if not user_id:
        return redirect("/login")

    conn = get_db()
    conn.row_factory = sqlite3.Row  
    cur = conn.cursor()

    cur.execute("SELECT * FROM records WHERE user_id = ?", (user_id,))
    rows = cur.fetchall()

    return render_template("history.html", records=rows)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)