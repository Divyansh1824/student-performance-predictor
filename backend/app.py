"""
app.py
------
Main Flask application for the Student Performance Predictor.

Responsibilities:
    - Serve the static frontend (login/signup + dashboard pages)
    - Provide a JSON API for signup / login / logout / auth check
    - Provide a JSON API to make predictions (using the ML model)
    - Provide a JSON API to fetch a user's prediction history
    - Persist users and predictions in SQLite

Session-based authentication is used (Flask's signed cookie session),
which is simple and sufficient for a beginner-friendly project like
this one. Passwords are hashed with werkzeug's security helpers -
never stored in plain text.
"""

import os
import sys
from functools import wraps

from flask import Flask, request, jsonify, session, send_from_directory

# Make the sibling "model" folder importable
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "model"))

import database as db
import auth
from predictor import predict_score

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

# NOTE: The frontend is served by this same Flask app (same origin), so
# cross-origin requests aren't part of the default setup and Flask-CORS
# isn't required. If you later split the frontend onto its own dev server
# (e.g. a different port), install flask-cors and add:
#   from flask_cors import CORS
#   CORS(app, supports_credentials=True)

db.init_db()


# ---------------------------------------------------------------------
# Auth guard decorator
# ---------------------------------------------------------------------

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Not authenticated. Please log in."}), 401
        return f(*args, **kwargs)
    return wrapper


# ---------------------------------------------------------------------
# Frontend routes (serve static HTML/CSS/JS)
# ---------------------------------------------------------------------

@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/dashboard.html")
def serve_dashboard():
    return send_from_directory(FRONTEND_DIR, "dashboard.html")


# ---------------------------------------------------------------------
# Auth API
# ---------------------------------------------------------------------

@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    error = auth.validate_username(username)
    if error:
        return jsonify({"error": error}), 400

    error = auth.validate_password(password)
    if error:
        return jsonify({"error": error}), 400

    if db.get_user_by_username(username):
        return jsonify({"error": "That username is already taken."}), 409

    password_hash = auth.hash_password(password)
    user_id = db.create_user(username, password_hash)

    session["user_id"] = user_id
    session["username"] = username

    return jsonify({"message": "Account created successfully.", "username": username}), 201


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    user = db.get_user_by_username(username)
    if not user or not auth.verify_password(password, user["password_hash"]):
        return jsonify({"error": "Invalid username or password."}), 401

    session["user_id"] = user["id"]
    session["username"] = user["username"]

    return jsonify({"message": "Logged in successfully.", "username": user["username"]}), 200


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."}), 200


@app.route("/api/check-auth", methods=["GET"])
def check_auth():
    if "user_id" in session:
        return jsonify({"authenticated": True, "username": session.get("username")}), 200
    return jsonify({"authenticated": False}), 200


# ---------------------------------------------------------------------
# Prediction API
# ---------------------------------------------------------------------

@app.route("/api/predict", methods=["POST"])
@login_required
def predict():
    data = request.get_json(silent=True) or {}

    try:
        study_hours = float(data.get("study_hours"))
        attendance_pct = float(data.get("attendance_pct"))
        previous_score = float(data.get("previous_score"))
    except (TypeError, ValueError):
        return jsonify({"error": "study_hours, attendance_pct, and previous_score must be numbers."}), 400

    # Server-side validation (defense in depth - frontend also validates)
    if not (0 <= study_hours <= 168):
        return jsonify({"error": "Study hours must be between 0 and 168 (hours in a week)."}), 400
    if not (0 <= attendance_pct <= 100):
        return jsonify({"error": "Attendance percentage must be between 0 and 100."}), 400
    if not (0 <= previous_score <= 100):
        return jsonify({"error": "Previous score must be between 0 and 100."}), 400

    result = predict_score(study_hours, attendance_pct, previous_score)

    db.save_prediction(
        user_id=session["user_id"],
        study_hours=study_hours,
        attendance_pct=attendance_pct,
        previous_score=previous_score,
        predicted_score=result["predicted_score"],
        performance_label=result["performance_label"],
    )

    return jsonify(result), 200


@app.route("/api/history", methods=["GET"])
@login_required
def history():
    records = db.get_predictions_for_user(session["user_id"])
    return jsonify({"history": records}), 200


# ---------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Endpoint not found."}), 404
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error. Please try again."}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001)
