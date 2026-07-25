"""
auth.py
-------
Basic authentication helpers: password hashing/verification and
simple input validation for username/password. Session management
itself (cookies) is handled directly in app.py via Flask's built-in
session object.
"""

import re
from werkzeug.security import generate_password_hash, check_password_hash

USERNAME_REGEX = re.compile(r"^[A-Za-z0-9_]{3,20}$")
MIN_PASSWORD_LENGTH = 6


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)


def validate_username(username: str):
    if not username or not isinstance(username, str):
        return "Username is required."
    if not USERNAME_REGEX.match(username):
        return "Username must be 3-20 characters (letters, numbers, underscore only)."
    return None


def validate_password(password: str):
    if not password or not isinstance(password, str):
        return "Password is required."
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."
    return None
