"""
predictor.py
------------
Loads the trained Linear Regression model (model.pkl) and exposes a
single helper function, predict_score(), that the Flask backend calls.

If model.pkl does not exist yet, it will attempt to train it on the
fly by calling train_model.py's logic, so the app still works out of
the box even if the user forgets to run train_model.py first.
"""

import os
import joblib
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")

_model = None  # lazy-loaded singleton


def _load_model():
    global _model
    if _model is not None:
        return _model

    if not os.path.exists(MODEL_PATH):
        # Auto-train if the model file is missing, so first-time
        # setup doesn't hard-fail if the user skipped the manual step.
        from train_model import train_and_save_model
        train_and_save_model()

    _model = joblib.load(MODEL_PATH)
    return _model


def get_performance_label(score: float) -> str:
    """Map a numeric predicted score to a friendly performance label."""
    if score >= 85:
        return "Excellent"
    elif score >= 70:
        return "Good"
    elif score >= 50:
        return "Average"
    else:
        return "Needs Improvement"


def predict_score(study_hours: float, attendance_pct: float, previous_score: float):
    """
    Predict a student's final score given study habits and history.

    Returns a dict: {"predicted_score": float, "performance_label": str}
    """
    model = _load_model()

    X = np.array([[study_hours, attendance_pct, previous_score]])
    raw_prediction = model.predict(X)[0]

    # Clamp to a realistic 0-100 range
    predicted_score = float(np.clip(raw_prediction, 0, 100))
    predicted_score = round(predicted_score, 2)

    label = get_performance_label(predicted_score)

    return {
        "predicted_score": predicted_score,
        "performance_label": label,
    }
