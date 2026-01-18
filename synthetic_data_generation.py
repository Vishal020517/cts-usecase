import numpy as np
import pandas as pd

# -----------------------------
# CONFIG
# -----------------------------
SEED = 42
N_SAMPLES = 8000   # increase for better ML performance
OUTPUT_FILE = "homecare_synthetic_data.csv"

np.random.seed(SEED)

# -----------------------------
# 1. PATIENT DEMOGRAPHICS
# -----------------------------
age = np.random.randint(45, 90, N_SAMPLES)
gender = np.random.randint(0, 2, N_SAMPLES)  # 0=female, 1=male
chronic_conditions = np.random.poisson(1.5, N_SAMPLES)
living_alone = np.random.binomial(1, 0.4, N_SAMPLES)

# -----------------------------
# 2. VITAL SIGNS (CORRELATED)
# -----------------------------
heart_rate = np.random.normal(75 + 0.15 * age, 12)
oxygen_saturation = np.random.normal(96 - 0.05 * chronic_conditions, 1.8)
systolic_bp = np.random.normal(120 + 0.5 * age, 15)
diastolic_bp = np.random.normal(78 + 0.3 * age, 10)
body_temperature = np.random.normal(36.8, 0.4, N_SAMPLES)

# -----------------------------
# 3. ACTIVITY & BEHAVIOR
# -----------------------------
steps_today = np.random.normal(4000 - 30 * age, 1200).clip(0)
sleep_hours = np.random.normal(6.5 - 0.02 * chronic_conditions, 1.4).clip(2, 10)
no_activity_hours = np.random.normal(5 + 0.1 * chronic_conditions, 3).clip(0, 24)
medication_adherence = np.random.binomial(1, 0.8 - 0.05 * chronic_conditions)
hydration_level = np.random.uniform(0.4, 1.0, N_SAMPLES)

# -----------------------------
# 4. HISTORICAL / TEMPORAL FEATURES
# -----------------------------
avg_heart_rate_7d = heart_rate + np.random.normal(0, 4, N_SAMPLES)
avg_steps_7d = steps_today + np.random.normal(0, 500, N_SAMPLES)
alerts_last_7d = np.random.poisson(0.6 + 0.3 * chronic_conditions)

# -----------------------------
# 5. LATENT RISK SCORE (NON-LINEAR)
# -----------------------------
latent_risk = (
    0.035 * age
    + 0.6 * chronic_conditions
    + 0.03 * (heart_rate - 70)
    - 0.06 * oxygen_saturation
    + 0.002 * systolic_bp
    - 0.0008 * steps_today
    - 0.45 * medication_adherence
    + 0.3 * alerts_last_7d
    + np.random.normal(0, 1.0, N_SAMPLES)
)

# -----------------------------
# 6. RISK LABEL GENERATION (PROBABILISTIC)
# -----------------------------
risk = pd.cut(
    latent_risk,
    bins=[-np.inf, -1.2, 1.2, np.inf],
    labels=[0, 1, 2]   # 0=Low, 1=Medium, 2=High
)

# -----------------------------
# 7. FINAL DATAFRAME
# -----------------------------
df = pd.DataFrame({
    "age": age,
    "gender": gender,
    "chronic_conditions": chronic_conditions,
    "living_alone": living_alone,

    "heart_rate": heart_rate,
    "oxygen_saturation": oxygen_saturation,
    "systolic_bp": systolic_bp,
    "diastolic_bp": diastolic_bp,
    "body_temperature": body_temperature,

    "steps_today": steps_today,
    "sleep_hours": sleep_hours,
    "no_activity_hours": no_activity_hours,
    "medication_adherence": medication_adherence,
    "hydration_level": hydration_level,

    "avg_heart_rate_7d": avg_heart_rate_7d,
    "avg_steps_7d": avg_steps_7d,
    "alerts_last_7d": alerts_last_7d,

    "risk": risk.astype(int)
})

# -----------------------------
# 8. SAVE DATASET
# -----------------------------
df.to_csv(OUTPUT_FILE, index=False)

print(f"✅ Synthetic dataset generated: {OUTPUT_FILE}")
print(df["risk"].value_counts(normalize=True))
