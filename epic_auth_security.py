# epic_auth_security.py
# EPIC: Performance, Security, and Accessibility (RIO-7)
# Stories: RIO-30 (Security Enhancement), RIO-28 (Performance Optimization)
# Assignee: Mahanth Gowda

import bcrypt
from db import fetch_all, execute


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())


def register_user(email, password, display_name):
    try:
        hashed = hash_password(password)
        execute("""
            INSERT INTO users (email, password_hash, display_name)
            VALUES (%s, %s, %s)
        """, (email, hashed, display_name))
        return True
    except Exception:
        return False


def login_user(email, password):
    rows = fetch_all("SELECT * FROM users WHERE email=%s", (email,))
    if not rows:
        return None
    user = rows[0]
    if check_password(password, user["password_hash"]):
        del user["password_hash"]
        return user
    return None


def audit_log(user_id, action, details=""):
    execute(
        "INSERT INTO audit_logs (user_id, action, details) VALUES (%s,%s,%s)",
        (user_id, action, details)
    )
