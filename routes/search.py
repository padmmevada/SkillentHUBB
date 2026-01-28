from __future__ import annotations

from flask import Blueprint, g, render_template, request

from models import User
from routes.auth import login_required

search_bp = Blueprint("search", __name__)


@search_bp.get("/search")
@login_required
def search():
    query = (request.args.get("q") or "").strip()
    results = []
    if query:
        like = f"%{query}%"
        results = (
            User.query.filter(
                (User.name.ilike(like)) | (User.headline.ilike(like))  # name or headline
            )
            .order_by(User.name.asc())
            .all()
        )

    return render_template("search.html", query=query, results=results)

