from __future__ import annotations

from functools import wraps

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from models import User, db

auth_bp = Blueprint("auth", __name__)


def login_required(view_func):
    """
    Simple decorator to protect routes.
    If user is not logged in, redirect to login page.
    """

    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if session.get("user_id") is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)

    return wrapper


@auth_bp.before_app_request
def load_logged_in_user():
    """
    Runs before every request. Puts the current user (or None) into `g.user`.
    """
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = db.session.get(User, user_id)


@auth_bp.get("/register")
def register():
    return render_template("register.html")


@auth_bp.post("/register")
def register_post():
    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""
    confirm = request.form.get("confirm_password") or ""

    # Basic validation
    if not name or not email or not password:
        flash("Name, email, and password are required.", "danger")
        return redirect(url_for("auth.register"))
    if password != confirm:
        flash("Passwords do not match.", "danger")
        return redirect(url_for("auth.register"))
    if len(password) < 6:
        flash("Password should be at least 6 characters.", "danger")
        return redirect(url_for("auth.register"))

    existing = User.query.filter_by(email=email).first()
    if existing:
        flash("An account with that email already exists.", "danger")
        return redirect(url_for("auth.register"))

    user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password),
        headline="",
        bio="",
        profile_picture=None,
    )
    db.session.add(user)
    db.session.commit()

    flash("Registration successful. Please log in.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.get("/login")
def login():
    return render_template("login.html")


@auth_bp.post("/login")
def login_post():
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""

    if not email or not password:
        flash("Email and password are required.", "danger")
        return redirect(url_for("auth.login"))

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        flash("Invalid email or password.", "danger")
        return redirect(url_for("auth.login"))

    session.clear()
    session["user_id"] = user.id

    flash("Logged in successfully.", "success")
    return redirect(url_for("post.feed"))


@auth_bp.get("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))

