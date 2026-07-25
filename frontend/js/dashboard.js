/**
 * dashboard.js
 * ------------
 * Handles the dashboard page: verifies the user is authenticated,
 * submits the prediction form, renders the result "stamp", and loads
 * / re-renders the prediction history table after every new prediction.
 */

const API_BASE = "";

const usernameDisplay = document.getElementById("usernameDisplay");
const logoutBtn = document.getElementById("logoutBtn");
const predictForm = document.getElementById("predictForm");
const formAlert = document.getElementById("formAlert");
const predictBtn = document.getElementById("predictBtn");

const resultEmpty = document.getElementById("resultEmpty");
const resultContent = document.getElementById("resultContent");
const resultStamp = document.getElementById("resultStamp");
const resultScoreText = document.getElementById("resultScoreText");
const resultLabel = document.getElementById("resultLabel");
const resultBlurb = document.getElementById("resultBlurb");

const historyTable = document.getElementById("historyTable");
const historyBody = document.getElementById("historyBody");
const historyEmpty = document.getElementById("historyEmpty");

const PERFORMANCE_META = {
  "Excellent": {
    color: "#2F6B3F",
    badgeClass: "badge-excellent",
    blurb: "Outstanding trajectory — keep this routine going.",
  },
  "Good": {
    color: "#2A6E86",
    badgeClass: "badge-good",
    blurb: "Solid performance expected. A little more consistency could push this higher.",
  },
  "Average": {
    color: "#A5821A",
    badgeClass: "badge-average",
    blurb: "On track, but there's room to improve with more focused study time.",
  },
  "Needs Improvement": {
    color: "#B4432D",
    badgeClass: "badge-needs",
    blurb: "This score suggests extra support is needed — consider increasing study hours and attendance.",
  },
};

function showFormAlert(message) {
  formAlert.textContent = message;
  formAlert.className = "alert show alert-error";
}

function hideFormAlert() {
  formAlert.className = "alert";
}

function clearFieldErrors() {
  document.querySelectorAll(".field-error").forEach((el) => el.classList.remove("show"));
  document.querySelectorAll(".form-field input").forEach((el) => el.classList.remove("invalid"));
}

function setFieldError(inputId, errorId) {
  document.getElementById(inputId).classList.add("invalid");
  document.getElementById(errorId).classList.add("show");
}

// ---------------- Auth check ----------------

async function requireAuth() {
  try {
    const res = await fetch(`${API_BASE}/api/check-auth`, { credentials: "include" });
    const data = await res.json();
    if (!data.authenticated) {
      window.location.href = "index.html";
      return;
    }
    usernameDisplay.textContent = data.username;
    loadHistory();
  } catch (err) {
    window.location.href = "index.html";
  }
}

requireAuth();

// ---------------- Logout ----------------

logoutBtn.addEventListener("click", async () => {
  try {
    await fetch(`${API_BASE}/api/logout`, { method: "POST", credentials: "include" });
  } finally {
    window.location.href = "index.html";
  }
});

// ---------------- Prediction form ----------------

function validateForm(studyHours, attendance, previousScore) {
  let valid = true;

  if (isNaN(studyHours) || studyHours < 0 || studyHours > 168) {
    setFieldError("studyHours", "studyHoursError");
    valid = false;
  }
  if (isNaN(attendance) || attendance < 0 || attendance > 100) {
    setFieldError("attendance", "attendanceError");
    valid = false;
  }
  if (isNaN(previousScore) || previousScore < 0 || previousScore > 100) {
    setFieldError("previousScore", "previousScoreError");
    valid = false;
  }

  return valid;
}

predictForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  hideFormAlert();
  clearFieldErrors();

  const studyHours = parseFloat(document.getElementById("studyHours").value);
  const attendance = parseFloat(document.getElementById("attendance").value);
  const previousScore = parseFloat(document.getElementById("previousScore").value);

  if (!validateForm(studyHours, attendance, previousScore)) {
    showFormAlert("Please fix the highlighted fields.");
    return;
  }

  predictBtn.disabled = true;
  predictBtn.innerHTML = `<span class="loader"></span> Predicting...`;

  try {
    const res = await fetch(`${API_BASE}/api/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({
        study_hours: studyHours,
        attendance_pct: attendance,
        previous_score: previousScore,
      }),
    });
    const data = await res.json();

    if (!res.ok) {
      if (res.status === 401) {
        window.location.href = "index.html";
        return;
      }
      showFormAlert(data.error || "Something went wrong. Please try again.");
      return;
    }

    renderResult(data.predicted_score, data.performance_label);
    loadHistory();
  } catch (err) {
    showFormAlert("Could not reach the server. Please try again.");
  } finally {
    predictBtn.disabled = false;
    predictBtn.textContent = "Predict Score";
  }
});

function renderResult(score, label) {
  const meta = PERFORMANCE_META[label] || PERFORMANCE_META["Average"];

  resultEmpty.style.display = "none";
  resultContent.classList.add("show");

  resultStamp.style.setProperty("--stamp-color", meta.color);
  resultScoreText.textContent = score;
  resultLabel.textContent = label;
  resultLabel.style.color = meta.color;
  resultBlurb.textContent = meta.blurb;
}

// ---------------- History ----------------

async function loadHistory() {
  try {
    const res = await fetch(`${API_BASE}/api/history`, { credentials: "include" });
    if (!res.ok) return;
    const data = await res.json();
    renderHistory(data.history || []);
  } catch (err) {
    // Silently ignore — history is non-critical to the core flow.
  }
}

function renderHistory(records) {
  if (!records.length) {
    historyTable.style.display = "none";
    historyEmpty.style.display = "block";
    return;
  }

  historyTable.style.display = "table";
  historyEmpty.style.display = "none";
  historyBody.innerHTML = "";

  records.forEach((r) => {
    const meta = PERFORMANCE_META[r.performance_label] || PERFORMANCE_META["Average"];
    const row = document.createElement("tr");

    const date = new Date(r.created_at);
    const dateStr = isNaN(date.getTime())
      ? r.created_at
      : date.toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" });

    row.innerHTML = `
      <td>${dateStr}</td>
      <td>${r.study_hours}</td>
      <td>${r.attendance_pct}%</td>
      <td>${r.previous_score}</td>
      <td class="score-cell">${r.predicted_score}</td>
      <td><span class="badge ${meta.badgeClass}">${r.performance_label}</span></td>
    `;
    historyBody.appendChild(row);
  });
}
