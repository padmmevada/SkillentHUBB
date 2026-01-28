from __future__ import annotations

from flask import Blueprint, g, jsonify, render_template

from models import Notification, db
from routes.auth import login_required

notification_bp = Blueprint("notification", __name__)


@notification_bp.get("/notifications")
@login_required
def notifications_page():
    notifications = Notification.query.filter_by(user_id=g.user.id).order_by(Notification.created_at.desc()).all()

    # Mark all as read when viewed
    Notification.query.filter_by(user_id=g.user.id, is_read=False).update({"is_read": True})
    db.session.commit()

    return render_template("notifications.html", notifications=notifications)


@notification_bp.get("/notifications/unread_count")
@login_required
def unread_count():
    count = Notification.query.filter_by(user_id=g.user.id, is_read=False).count()
    return jsonify({"ok": True, "unread_count": count})

