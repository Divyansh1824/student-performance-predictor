# Student Performance Predictor

A simple full-stack AI/ML web app that predicts a student's expected final
exam score from three inputs — study hours, attendance percentage, and
previous exam score — using a scikit-learn Linear Regression model. Includes
basic username/password authentication and a saved prediction history per
user.

```
student-performance-predictor/
├── backend/            Flask API + SQLite database
│   ├── app.py           Main Flask app (routes, sessions)
│   ├── auth.py           Password hashing + input validation
│   ├── database.py       SQLite schema + query helpers
│   ├── requirements.txt
│   └── students.db       Created automatically on first run
├── model/               Machine learning model
│   ├── train_model.py    Trains & saves the Linear Regression model
│   ├── predictor.py      Loads the model and returns predictions
│   └── model.pkl          Created automatically on first run
├── frontend/            Plain HTML / CSS / JS UI (served by Flask)
│   ├── index.html         Login / Sign up page
│   ├── dashboard.html     Prediction form + history
│   ├── css/style.css
│   └── js/
│       ├── auth.js
│       └── dashboard.js
└── README.md
```

## How it works

1. **Sign up / Log in** — Passwords are hashed with Werkzeug's security
   helpers and never stored in plain text. Sessions are managed with
   Flask's signed cookie session.
2. **Enter your data** — On the dashboard, enter study hours per week,
   attendance percentage, and your previous exam score.
3. **Get a prediction** — The backend runs the numbers through a trained
   Linear Regression model and returns a predicted final score (0-100)
   plus a performance label:
   - **85-100** → Excellent
   - **70-84** → Good
   - **50-69** → Average
   - **Below 50** → Needs Improvement
4. **History** — Every prediction is saved to SQLite and listed on the
   dashboard, newest first.

> **Note on the model:** Since no real student dataset is bundled with this
> project, `train_model.py` generates a realistic *synthetic* dataset (using
> a known formula plus random noise) to train the model on. For production
> use, replace `generate_synthetic_data()` in `model/train_model.py` with
> code that loads your own labeled dataset (e.g. a CSV of real student
> records), then re-run the training script.

## Requirements

- Python 3.9+
- pip

## Setup instructions

### 1. Clone / unzip the project and enter the backend folder

```bash
cd student-performance-predictor/backend
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Train the ML model

This creates `model/model.pkl`. (If you skip this step, the backend will
auto-train the model the first time a prediction is requested.)

```bash
cd ../model
python train_model.py
cd ../backend
```

### 5. Run the backend server

```bash
python app.py
```

The server starts at **http://localhost:5000** and also serves the frontend,
so you don't need a separate frontend server.

### 6. Open the app

Visit **http://localhost:5000** in your browser, create an account, log in,
and start predicting.

## API reference

All endpoints are prefixed with `/api`. Session cookies are used for auth,
so requests from the frontend must include `credentials: "include"`.

| Method | Endpoint         | Auth required | Description                          |
|--------|------------------|---------------|---------------------------------------|
| POST   | `/api/signup`    | No            | Create a new account                  |
| POST   | `/api/login`     | No            | Log in                                |
| POST   | `/api/logout`    | Yes           | Log out / clear session               |
| GET    | `/api/check-auth`| No            | Check current session status          |
| POST   | `/api/predict`   | Yes           | Submit inputs, get a prediction       |
| GET    | `/api/history`   | Yes           | Get the logged-in user's history      |

### Example: `POST /api/predict`

Request body:
```json
{
  "study_hours": 12,
  "attendance_pct": 88,
  "previous_score": 75
}
```

Response:
```json
{
  "predicted_score": 79.42,
  "performance_label": "Good"
}
```

## Tech stack

- **Backend:** Flask, Flask-CORS, Werkzeug (password hashing)
- **ML:** scikit-learn (LinearRegression), NumPy, joblib
- **Database:** SQLite (via Python's built-in `sqlite3`)
- **Frontend:** Vanilla HTML, CSS, and JavaScript (no build step required)

## Troubleshooting

- **"Could not reach the server"** on the login page — make sure
  `python app.py` is running and you're visiting `http://localhost:5000`
  (not opening `index.html` directly as a `file://` URL).
- **Port already in use** — change the port in the last line of
  `backend/app.py` (`app.run(debug=True, port=5000)`) to a free port.
- **Model errors on first prediction** — this is usually just the
  auto-training step running; it completes in a few seconds and only
  happens once.

## Extending this project

- Swap the synthetic training data for a real, labeled dataset.
- Try a `RandomForestRegressor` instead of `LinearRegression` in
  `model/train_model.py` for non-linear relationships.
- Add password reset, email verification, or OAuth login.
- Add charts (e.g. Chart.js) to visualize score trends over time.
- Add pagination or filtering to the prediction history table.
