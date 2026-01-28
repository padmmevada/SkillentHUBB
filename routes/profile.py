from __future__ import annotations

import os
from datetime import date
from pathlib import Path

from flask import Blueprint, flash, g, redirect, render_template, request, url_for, current_app
from werkzeug.utils import secure_filename

from models import Education, Experience, User, db
from routes.auth import login_required

profile_bp = Blueprint("profile", __name__)


def _allowed_image(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in {"png", "jpg", "jpeg", "gif", "webp"}


def _parse_date(value: str) -> date | None:
    value = (value or "").strip()
    if not value:
        return None
    try:
        # HTML date input returns YYYY-MM-DD
        y, m, d = value.split("-")
        return date(int(y), int(m), int(d))
    except Exception:
        return None


@profile_bp.get("/profile")
@login_required
def my_profile():
    return redirect(url_for("profile.view_profile", user_id=g.user.id))


@profile_bp.get("/users/<int:user_id>")
@login_required
def view_profile(user_id: int):
    user = db.session.get(User, user_id)
    if not user:
        flash("User not found.", "danger")
        return redirect(url_for("post.feed"))

    return render_template("profile.html", profile_user=user, is_own=(g.user.id == user.id))


@profile_bp.post("/profile/update")
@login_required
def update_profile():
    name = (request.form.get("name") or "").strip()
    headline = (request.form.get("headline") or "").strip()
    bio = (request.form.get("bio") or "").strip()

    if not name:
        flash("Name is required.", "danger")
        return redirect(url_for("profile.view_profile", user_id=g.user.id))

    g.user.name = name
    g.user.headline = headline
    g.user.bio = bio

    # Optional picture upload
    file = request.files.get("profile_picture")
    if file and file.filename:
        filename = secure_filename(file.filename)
        if not _allowed_image(filename):
            flash("Profile picture must be an image (png/jpg/jpeg/gif/webp).", "danger")
            return redirect(url_for("profile.view_profile", user_id=g.user.id))

        # Save file under static/uploads with a user-specific name
        ext = filename.rsplit(".", 1)[-1].lower()
        saved_name = f"user_{g.user.id}.{ext}"
        save_path = Path(current_app.config["UPLOAD_FOLDER"]) / saved_name
        file.save(save_path)

        # Store path relative to /static
        g.user.profile_picture = f"uploads/{saved_name}"

    db.session.commit()
    flash("Profile updated.", "success")
    return redirect(url_for("profile.view_profile", user_id=g.user.id))


@profile_bp.post("/profile/experience/add")
@login_required
def add_experience():
    title = (request.form.get("title") or "").strip()
    company = (request.form.get("company") or "").strip()
    start_date = _parse_date(request.form.get("start_date") or "")
    end_date = _parse_date(request.form.get("end_date") or "")
    description = (request.form.get("description") or "").strip()

    if not title or not company or not start_date:
        flash("Title, company, and start date are required for experience.", "danger")
        return redirect(url_for("profile.view_profile", user_id=g.user.id))

    exp = Experience(
        user_id=g.user.id,
        title=title,
        company=company,
        start_date=start_date,
        end_date=end_date,
        description=description or None,
    )
    db.session.add(exp)
    db.session.commit()

    flash("Experience added.", "success")
    return redirect(url_for("profile.view_profile", user_id=g.user.id))


@profile_bp.post("/profile/education/add")
@login_required
def add_education():
    school = (request.form.get("school") or "").strip()
    degree = (request.form.get("degree") or "").strip()
    field_of_study = (request.form.get("field_of_study") or "").strip()
    start_date = _parse_date(request.form.get("start_date") or "")
    end_date = _parse_date(request.form.get("end_date") or "")
    description = (request.form.get("description") or "").strip()

    if not school or not start_date:
        flash("School and start date are required for education.", "danger")
        return redirect(url_for("profile.view_profile", user_id=g.user.id))

    edu = Education(
        user_id=g.user.id,
        school=school,
        degree=degree or None,
        field_of_study=field_of_study or None,
        start_date=start_date,
        end_date=end_date,
        description=description or None,
    )
    db.session.add(edu)
    db.session.commit()

    flash("Education added.", "success")
    return redirect(url_for("profile.view_profile", user_id=g.user.id))

