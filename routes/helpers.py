"""Shared request lifecycle, session, and pipeline helpers for TUGMA routes."""

from functools import wraps

from flask import flash, g, redirect, session, url_for

from services.account_service import DAYS, LANGUAGES
from services.auth_service import get_user
from services.migrations import DB_PATH
from services.pipeline import fmt12, fmt_range, run_pipeline
from services.session_service import list_sessions
from src.database import Database


def get_db():
    if "db" not in g:
        g.db = Database(DB_PATH)
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    if "current_user" not in g:
        g.current_user = get_user(get_db(), uid)
    return g.current_user


def initials(name):
    parts = [p for p in (name or "").split() if p]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def active_mode(user):
    if not user or user["role"] == "admin":
        return None
    modes = user["modes"]
    mode = session.get("mode")
    if mode not in modes and modes:
        mode = modes[0]
        session["mode"] = mode
    return mode


def get_multi_subject_mode():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    row = db.fetch_one("SELECT value FROM app_settings WHERE key = 'multi_subject'")
    if row is None:
        return True
    return bool(row["value"] == "1")


def set_multi_subject_mode(enabled):
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    db.execute(
        "INSERT INTO app_settings (key, value) VALUES ('multi_subject', ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        ("1" if enabled else "0",),
    )


def get_pipeline_data():
    cap_mode = session.get("cap_mode", "stored")
    cap_uniform = int(session.get("cap_uniform", 1))
    multi_subject = get_multi_subject_mode()
    if DB_PATH.exists():
        stat = DB_PATH.stat()
        db_signature = (stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size)
    else:
        db_signature = (0, 0, 0)
    return run_pipeline(db_signature, cap_mode, cap_uniform, multi_subject=multi_subject)


def inject_globals():
    user = current_user()
    mode = active_mode(user)
    notif_count = 0
    tutor_verified = None
    if user and user["role"] == "member":
        if user["tutor_id"]:
            t_row = get_db().fetch_one("SELECT verified FROM tutors WHERE tutor_id = ?", (user["tutor_id"],))
            tutor_verified = bool(t_row["verified"]) if t_row else False
        if mode:
            try:
                tabs = list_sessions(get_db(), user["user_id"], mode)
                notif_count = len(tabs["reply"]) if mode == "Tutoring" else len(tabs["sent"])
            except Exception:
                notif_count = 0
    return {
        "user": user,
        "mode": mode,
        "tutor_verified": tutor_verified,
        "initials": initials,
        "fmt12": fmt12,
        "fmt_range": fmt_range,
        "notif_count": notif_count,
        "DAYS": DAYS,
        "LANGUAGES": LANGUAGES,
    }


def login_required(role=None):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = current_user()
            if not user:
                session.clear()
                return redirect(url_for("login_page"))
            if role == "admin" and user["role"] != "admin":
                flash("Administrator access is required.", "error")
                return redirect(url_for("home"))
            if role == "member" and user["role"] == "admin":
                return redirect(url_for("admin_home"))
            return fn(*args, **kwargs)
        return wrapper
    return decorator
