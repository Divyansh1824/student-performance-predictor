"""
train_model.py
----------------
Trains a simple Linear Regression model that predicts a student's
expected final exam score based on:
    - study_hours        (hours studied per week)
    - attendance_pct     (attendance percentage, 0-100)
    - previous_score      (previous exam score, 0-100)

Since we don't have a real-world dataset handy, this script generates
a realistic synthetic dataset using a known underlying formula plus
random noise, then trains a scikit-learn LinearRegression model on it.
The trained model is saved to model.pkl using joblib so the backend
can load it at runtime.

Run this once before starting the backend:
    python train_model.py
"""

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import os

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

N_SAMPLES = 2000


def generate_synthetic_data(n_samples: int = N_SAMPLES):
    """Generate synthetic (but realistic) training data."""
    study_hours = np.random.uniform(0, 20, n_samples)          # 0-20 hrs/week
    attendance_pct = np.random.uniform(40, 100, n_samples)     # 40-100 %
    previous_score = np.random.uniform(20, 100, n_samples)     # 20-100

    # Underlying "true" relationship (weights are illustrative, not
    # derived from a real dataset):
    #   final_score = 0.35*previous_score + 1.8*study_hours
    #                 + 0.25*attendance_pct + noise, clipped to [0, 100]
    noise = np.random.normal(0, 4, n_samples)

    final_score = (
        0.35 * previous_score
        + 1.8 * study_hours
        + 0.25 * attendance_pct
        + noise
    )
    final_score = np.clip(final_score, 0, 100)

    X = np.column_stack([study_hours, attendance_pct, previous_score])
    y = final_score
    return X, y


def train_and_save_model():
    X, y = generate_synthetic_data()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_SEED
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    print("Model training complete.")
    print(f"  Mean Absolute Error: {mae:.2f}")
    print(f"  R^2 Score:           {r2:.3f}")
    print(f"  Coefficients:        {model.coef_}")
    print(f"  Intercept:           {model.intercept_:.2f}")

    output_path = os.path.join(os.path.dirname(__file__), "model.pkl")
    joblib.dump(model, output_path)
    print(f"Model saved to: {output_path}")


if __name__ == "__main__":
    train_and_save_model()
