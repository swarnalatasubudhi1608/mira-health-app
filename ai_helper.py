import numpy as np
from sklearn.ensemble import RandomForestClassifier
import warnings
warnings.filterwarnings("ignore")

# ── Training data ──────────────────────────────────────────────
# Each row: [glucose, haemoglobin, cholesterol]
# Labels: 0=Normal, 1=Prediabetic, 2=Diabetic, 3=Anaemic, 4=High Cholesterol

X_train = np.array([
    # Normal
    [90,  14.0, 180], [85,  13.5, 170], [95,  15.0, 190],
    [88,  14.5, 175], [92,  13.8, 185], [80,  14.2, 172],
    [87,  15.2, 178], [93,  13.9, 182], [91,  14.8, 176],
    [89,  14.1, 188],

    # Prediabetic (glucose 100–125)
    [110, 13.5, 195], [115, 14.0, 200], [120, 13.8, 205],
    [108, 14.2, 192], [118, 13.6, 198], [112, 14.5, 202],
    [122, 13.9, 196], [105, 14.1, 199], [119, 13.7, 204],
    [113, 14.3, 197],

    # Diabetic (glucose > 126)
    [180, 13.0, 220], [200, 12.5, 230], [250, 12.0, 240],
    [160, 13.2, 215], [210, 12.8, 235], [170, 13.1, 225],
    [230, 12.3, 245], [190, 12.9, 218], [220, 12.6, 238],
    [240, 12.1, 242],

    # Anaemic (low haemoglobin: <12 female, <13 male)
    [90,  9.0, 180],  [88,  8.5, 175],  [92,  10.0, 185],
    [85,  9.5, 170],  [91,  8.0, 182],  [87,  10.5, 178],
    [93,  9.2, 188],  [86,  8.8, 173],  [94,  9.8, 183],
    [89,  8.3, 176],

    # High Cholesterol (> 240)
    [90,  14.0, 260], [88,  13.5, 270], [92,  14.5, 280],
    [85,  14.2, 265], [91,  13.8, 275], [87,  14.3, 255],
    [93,  13.9, 285], [86,  14.1, 268], [94,  13.7, 272],
    [89,  14.4, 258],
])

y_train = np.array(
    [0]*10 +   # Normal
    [1]*10 +   # Prediabetic
    [2]*10 +   # Diabetic
    [3]*10 +   # Anaemic
    [4]*10     # High Cholesterol
)

# ── Labels and advice ──────────────────────────────────────────
CONDITIONS = {
    0: ("Normal", "All blood values are within healthy ranges. Maintain a balanced diet and regular exercise."),
    1: ("Prediabetic", "Glucose is slightly elevated, indicating prediabetes risk. Reduce sugar intake and increase physical activity."),
    2: ("Diabetic Risk", "Glucose levels are significantly high, suggesting diabetes risk. Immediate medical consultation is strongly advised."),
    3: ("Anaemic", "Haemoglobin is low, indicating possible anaemia. Consider iron-rich foods or supplements and consult a doctor."),
    4: ("High Cholesterol Risk", "Cholesterol is above the healthy range. Adopt a low-fat diet and consult a healthcare provider."),
}

# ── Train the model once when the module loads ─────────────────
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# ── Prediction function ────────────────────────────────────────
def get_health_remarks(glucose, haemoglobin, cholesterol):
    input_data = np.array([[glucose, haemoglobin, cholesterol]])
    prediction = model.predict(input_data)[0]
    probabilities = model.predict_proba(input_data)[0]
    confidence = round(probabilities[prediction] * 100, 1)

    condition, advice = CONDITIONS[prediction]
    return f"Condition: {condition} (Confidence: {confidence}%). {advice}"