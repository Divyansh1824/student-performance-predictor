/**
 * auth.js
 * -------
 * Handles the login / signup page: tab switching, client-side
 * validation, and talking to the Flask backend's /api/login and
 * /api/signup endpoints. On success, redirects to dashboard.html.
 */

const API_BASE = ""; // same-origin (Flask serves the frontend too)

const tabLogin = document.getElementById("tabLogin");
const tabSignup = document.getElementById("tabSignup");
const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");
const alertBox = document.getElementById("alertBox");

function showAlert(message, type = "error") {
  alertBox.textContent = message;
  alertBox.className = `alert show alert-${type}`;
}

function hideAlert() {
  alertBox.className = "alert";
}

function switchTab(target) {
  hideAlert();
  const isLogin = target === "login";
  tabLogin.classList.toggle("active", isLogin);
  tabSignup.classList.toggle("active", !isLogin);
  loginForm.style.display = isLogin ? "block" : "none";
  signupForm.style.display = isLogin ? "none" : "block";
}

tabLogin.addEventListener("click", () => switchTab("login"));
tabSignup.addEventListener("click", () => switchTab("signup"));

// If already logged in, skip straight to the dashboard.
(async function checkExistingSession() {
  try {
    const res = await fetch(`${API_BASE}/api/check-auth`, {
      credentials: "include",
    });
    const data = await res.json();
    if (data.authenticated) {
      window.location.href = "dashboard.html";
    }
  } catch (err) {
    // Backend may not be reachable yet (e.g. still starting up) — ignore.
  }
})();

// ---------------- Login ----------------

loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  hideAlert();

  const username = document.getElementById("loginUsername").value.trim();
  const password = document.getElementById("loginPassword").value;
  const btn = document.getElementById("loginBtn");

  if (!username || !password) {
    showAlert("Please fill in both fields.");
    return;
  }

  btn.disabled = true;
  btn.innerHTML = `<span class="loader"></span> Logging in...`;

  try {
    const res = await fetch(`${API_BASE}/api/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();

    if (!res.ok) {
      showAlert(data.error || "Login failed. Please try again.");
      return;
    }

    window.location.href = "dashboard.html";
  } catch (err) {
    showAlert("Could not reach the server. Is the backend running?");
  } finally {
    btn.disabled = false;
    btn.textContent = "Log In";
  }
});

// ---------------- Signup ----------------

signupForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  hideAlert();

  const username = document.getElementById("signupUsername").value.trim();
  const password = document.getElementById("signupPassword").value;
  const confirmPassword = document.getElementById("signupPasswordConfirm").value;
  const btn = document.getElementById("signupBtn");

  if (!username || !password || !confirmPassword) {
    showAlert("Please fill in all fields.");
    return;
  }

  if (!/^[A-Za-z0-9_]{3,20}$/.test(username)) {
    showAlert("Username must be 3-20 characters (letters, numbers, underscore only).");
    return;
  }

  if (password.length < 6) {
    showAlert("Password must be at least 6 characters long.");
    return;
  }

  if (password !== confirmPassword) {
    showAlert("Passwords do not match.");
    return;
  }

  btn.disabled = true;
  btn.innerHTML = `<span class="loader"></span> Creating account...`;

  try {
    const res = await fetch(`${API_BASE}/api/signup`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();

    if (!res.ok) {
      showAlert(data.error || "Could not create account. Please try again.");
      return;
    }

    window.location.href = "dashboard.html";
  } catch (err) {
    showAlert("Could not reach the server. Is the backend running?");
  } finally {
    btn.disabled = false;
    btn.textContent = "Create Account";
  }
});
