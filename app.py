from flask import Flask, render_template, request
import numpy as np
import pandas as pd
import sqlite3

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# Initialize Flask App
app = Flask(__name__)

# Load Dataset
data = pd.read_csv("heart.csv")

# Features & Target
X = data.drop("target", axis=1)
y = data["target"]

# Scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train-Test Split
X_train, X_test, y_train, y_test =train_test_split(
    X_scaled, y, test_size=0.2, random_state=42
)

# Train Model
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

print("✅ Model Ready!")

# Home Page
from flask import Flask, render_template, request, redirect, url_for, session

app.secret_key = "heart_secret_key"

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Change these credentials if you want
        if username == "admin" and password == "admin123":
            session["user"] = username
            return redirect(url_for("home"))
        else:
            return render_template("login.html", error="Invalid Username or Password")

    return render_template("login.html")


@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
@app.route("/predict")
def prediction_page():
    return render_template("predict.html")


@app.route("/about")
def about():
    return render_template("about.html")
@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("predictions.db")

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total_predictions = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM predictions WHERE risk_level='HIGH RISK'"
    )
    high_risk = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM predictions WHERE risk_level='MEDIUM RISK'"
    )
    medium_risk = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM predictions WHERE risk_level='LOW RISK'"
    )
    low_risk = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total_predictions=total_predictions,
        high_risk=high_risk,
        medium_risk=medium_risk,
        low_risk=low_risk
    )
@app.route("/history")
def history():

    conn = sqlite3.connect("predictions.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM predictions")

    records = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        records=records
    )

# Prediction Route
@app.route("/predict-result", methods=["POST"])
def predict():
    age = int(request.form["age"])
    sex = int(request.form["sex"])
    cp = int(request.form["cp"])
    trestbps = int(request.form["trestbps"])
    chol = int(request.form["chol"])
    thalach = int(request.form["thalach"])
    exang = int(request.form["exang"])
    oldpeak = float(request.form["oldpeak"])
    slope = int(request.form["slope"])
    ca = int(request.form["ca"])
    thal = int(request.form["thal"])

    sample_df = pd.DataFrame([[age, sex, cp, trestbps, chol,
                               thalach, exang, oldpeak, slope, ca, thal]],
                             columns=X.columns)

    sample_scaled = scaler.transform(sample_df)

    result = model.predict(sample_scaled)

    risk_score = model.predict_proba(sample_scaled)[0][1] * 100
    if risk_score >= 70:
        risk_level = "HIGH RISK"

    elif risk_score >= 40:
        risk_level = "MEDIUM RISK"

    else:
        risk_level = "LOW RISK"

    if result[0] == 1:
        prediction = "High Risk of Heart Disease"

        tips = [
            "Consult a cardiologist",
            "Reduce cholesterol intake",
            "Exercise regularly",
            "Monitor blood pressure"
        ]

    else:
        prediction = "No Risk of Heart Disease"

        tips = [
            "Maintain healthy diet",
            "Continue regular exercise",
            "Annual health checkup",
            "Stay hydrated"
        ]
    conn = sqlite3.connect("predictions.db")

    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO predictions (prediction, risk_score, risk_level) VALUES (?, ?, ?)",
        (prediction, round(risk_score, 2), risk_level)
    )

    conn.commit()

    conn.close()
    return render_template(
        "result.html",
        prediction=prediction,
        risk_score=round(risk_score, 2),
        risk_level=risk_level,
        tips=tips
    )
# Run App
if __name__ == "__main__":
    app.run(debug=True)
