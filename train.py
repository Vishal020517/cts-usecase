import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

# --------------------------------
# CONFIG
# --------------------------------
DATA_PATH = "homecare_synthetic_data.csv"
MODEL_OUTPUT = "best_risk_model.pkl"
SCALER_OUTPUT = "scaler.pkl"
RANDOM_STATE = 42

# --------------------------------
# 1. LOAD DATA
# --------------------------------
df = pd.read_csv(DATA_PATH)

X = df.drop("risk", axis=1)
y = df["risk"]

# --------------------------------
# 2. TRAIN / TEST SPLIT
# --------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    stratify=y,
    random_state=RANDOM_STATE
)

# --------------------------------
# 3. FEATURE SCALING
# --------------------------------
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# --------------------------------
# 4. MODELS TO TRAIN
# --------------------------------
models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=RANDOM_STATE
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        class_weight="balanced",
        random_state=RANDOM_STATE
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=4,
        random_state=RANDOM_STATE
    )
}

# --------------------------------
# 5. TRAIN & EVALUATE
# --------------------------------
best_model = None
best_f1 = 0

for name, model in models.items():
    print(f"\n========== Training {name} ==========\n")

    model.fit(X_train_scaled, y_train)

    preds = model.predict(X_test_scaled)

    print("Classification Report:")
    print(classification_report(y_test, preds))

    cm = confusion_matrix(y_test, preds)
    print("Confusion Matrix:")
    print(cm)

    # Focus on F1-score of HIGH RISK (class 2)
    report = classification_report(y_test, preds, output_dict=True)
    high_risk_f1 = report["2"]["f1-score"]

    print(f"High Risk F1 Score: {high_risk_f1:.4f}")

    if high_risk_f1 > best_f1:
        best_f1 = high_risk_f1
        best_model = model

# --------------------------------
# 6. SAVE BEST MODEL
# --------------------------------
joblib.dump(best_model, MODEL_OUTPUT)
joblib.dump(scaler, SCALER_OUTPUT)

print("\n✅ Best model saved:", MODEL_OUTPUT)
print("✅ Scaler saved:", SCALER_OUTPUT)
print(f"🏆 Best High-Risk F1 Score: {best_f1:.4f}")
