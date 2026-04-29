import joblib
import pandas as pd

# Load model and feature list
PIPELINE_PATH = "heart_disease_pipeline.pkl"
FEATURES_PATH = "heart_feature_cols.pkl"

pipeline = joblib.load(PIPELINE_PATH)
feature_cols = joblib.load(FEATURES_PATH)


# -------------------------------
# Rule-based scoring
# -------------------------------
def compute_rule_score(data):
    score = 0

    if data["BMI"] >= 30:
        score += 0.25
    elif data["BMI"] >= 25:
        score += 0.15

    if data["Smoking_History"] == "Current":
        score += 0.25

    if data["Exercise"] in ["None", "1-2 days/week"]:
        score += 0.2

    if data["Fried_Food_Consumption"] >= 3:
        score += 0.15

    return min(score, 1.0)


# -------------------------------
# Explainability
# -------------------------------
def get_risk_factors(data):
    factors = []

    if data["BMI"] >= 30:
        factors.append("High BMI (Obese)")
    elif data["BMI"] >= 25:
        factors.append("Elevated BMI (Overweight)")

    if data["Smoking_History"] == "Current":
        factors.append("Active smoking")

    if data["Exercise"] in ["None", "1-2 days/week"]:
        factors.append("Low physical activity")

    if data["Fried_Food_Consumption"] >= 3:
        factors.append("High fried food intake")

    if data["Fruit_Consumption"] < 2:
        factors.append("Low fruit intake")

    if data["Green_Vegetables_Consumption"] < 2:
        factors.append("Low vegetable intake")

    return factors


# -------------------------------
# Personalized Advice
# -------------------------------
def generate_advice(data):
    advice = []

    if data["BMI"] >= 30:
        advice.append("Reduce weight with a balanced diet and daily exercise.")
    elif data["BMI"] < 18.5:
        advice.append("Increase calorie intake with protein-rich foods.")

    if data["Exercise"] in ["None", "1-2 days/week"]:
        advice.append("Do at least 30 mins of brisk walking or cardio 5 days/week.")

    if data["Smoking_History"] == "Current":
        advice.append("Quit smoking immediately to reduce heart risk.")

    if data["Alcohol_Consumption"] in ["Moderate", "High"]:
        advice.append("Limit alcohol to occasional consumption.")

    if data["Fruit_Consumption"] < 2:
        advice.append("Eat fruits daily (apple, banana, orange, papaya).")

    if data["Green_Vegetables_Consumption"] < 2:
        advice.append("Add vegetables like spinach, broccoli, beans.")

    if data["Fried_Food_Consumption"] >= 3:
        advice.append("Avoid fried foods like chips, fries, and fast food.")

    return advice


# -------------------------------
# Prediction function
# -------------------------------
def predict_heart_risk(input_dict: dict):
    """
    Returns:
    - final probability
    - risk label
    - contributing factors
    - advice list
    """

    # Convert to DataFrame
    df = pd.DataFrame([input_dict])

    # Ensure correct feature order
    df = df[feature_cols]

    # ML probability
    ml_prob = pipeline.predict_proba(df)[0, 1]

    # Rule-based score
    rule_score = compute_rule_score(input_dict)

    # Hybrid score
    final_prob = 0.6 * ml_prob + 0.4 * rule_score

    # Labeling
    if final_prob >= 0.5:
        label = "High risk"
    elif final_prob >= 0.3:
        label = "Medium risk"
    else:
        label = "Low risk"

    # Explainability
    factors = get_risk_factors(input_dict)

    # Advice
    advice = generate_advice(input_dict)

    return final_prob, label, factors, advice