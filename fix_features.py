import joblib

FEATURES_PATH = "heart_feature_cols.pkl"

# Load the saved feature names
feature_cols = joblib.load(FEATURES_PATH)
print("Before:", feature_cols)

# Replace wrong name with the model's actual column name
fixed = []
for col in feature_cols:
    if col == "Fried_Food_Consumption":
        fixed.append("FriedPotato_Consumption")
    else:
        fixed.append(col)

print("After:", fixed)

# Save back to the same file
joblib.dump(fixed, FEATURES_PATH)
print("Saved fixed feature list.")