"""Public and authentication routes for the TUGMA web application."""

from flask import flash, redirect, render_template, request, session, url_for

import routes.helpers as helpers
from routes.helpers import login_required
from services.account_service import add_profile
from services.auth_service import AuthError, login as auth_login, register as auth_register


def register_auth_routes(app):
    @app.route("/")
    def index():
        user = helpers.current_user()
        if user:
            if user["role"] == "admin":
                return redirect(url_for("admin_home"))
            return redirect(url_for("home"))
        return render_template("landing.html")

    @app.route("/login", methods=["GET", "POST"])
    def login_page():
        user = helpers.current_user()
        if user:
            return redirect(url_for("admin_home" if user["role"] == "admin" else "home"))

        if request.method == "POST":
            email = request.form.get("email", "")
            password = request.form.get("password", "")
            try:
                logged_in = auth_login(helpers.get_db(), email, password)
                if logged_in["role"] == "admin":
                    flash("Administrator accounts must sign in through Admin Login.", "error")
                    return render_template("login.html")
                session["user_id"] = logged_in["user_id"]
                session["mode"] = logged_in["modes"][0] if logged_in["modes"] else None
                return redirect(url_for("home"))
            except AuthError as err:
                flash(str(err), "error")
        return render_template("login.html")

    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login_page():
        user = helpers.current_user()
        if user and user["role"] == "admin":
            return redirect(url_for("admin_home"))

        if request.method == "POST":
            email = request.form.get("email", "")
            password = request.form.get("password", "")
            try:
                logged_in = auth_login(helpers.get_db(), email, password)
                if logged_in["role"] != "admin":
                    flash("This login is restricted to TUGMA administrators.", "error")
                else:
                    session["user_id"] = logged_in["user_id"]
                    return redirect(url_for("admin_home"))
            except AuthError as err:
                flash(str(err), "error")
        return render_template("admin_login.html")

    @app.route("/register", methods=["GET", "POST"])
    def register_page():
        if helpers.current_user():
            return redirect(url_for("home"))

        if request.method == "POST":
            full_name = request.form.get("full_name", "")
            email = request.form.get("email", "")
            course = request.form.get("course", "")
            role = request.form.get("role", "student")
            try:
                grade_level = int(request.form.get("grade_level", 1))
            except ValueError:
                grade_level = 0
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")
            try:
                created = auth_register(
                    helpers.get_db(), full_name, email, password, confirm,
                    role, grade_level, course,
                )
                session["user_id"] = created["user_id"]
                session["mode"] = created["modes"][0] if created["modes"] else None
                flash("Welcome to TUGMA! Your account has been created.", "success")
                return redirect(url_for("home"))
            except AuthError as err:
                flash(str(err), "error")
        return render_template("register.html")

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.route("/mode", methods=["POST"])
    @login_required("member")
    def switch_mode():
        user = helpers.current_user()
        target = request.form.get("mode")
        if target in user["modes"]:
            session["mode"] = target
        elif target in ("Learning", "Tutoring"):
            kind = "student" if target == "Learning" else "tutor"
            try:
                add_profile(helpers.get_db(), user["user_id"], kind)
                session["mode"] = target
                flash(
                    "Tutor profile created! An administrator will verify it shortly."
                    if kind == "tutor" else "Student profile created!",
                    "success",
                )
            except AuthError as err:
                flash(str(err), "error")
        return redirect(request.referrer or url_for("home"))
