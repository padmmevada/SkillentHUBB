from __future__ import annotations

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from models import Connection, Notification, User, db
from routes.auth import login_required

connection_bp = Blueprint("connection", __name__)


def _get_connection_between(user_a_id: int, user_b_id: int):
    return Connection.query.filter(
        db.or_(
            db.and_(Connection.requester_id == user_a_id, Connection.receiver_id == user_b_id),
            db.and_(Connection.requester_id == user_b_id, Connection.receiver_id == user_a_id),
        )
    ).first()


@connection_bp.get("/connections")
@login_required
def connections_page():
    # Pending requests received by current user
    pending_received = Connection.query.filter_by(receiver_id=g.user.id, status="pending").all()

    # Accepted connections (either direction)
    accepted = Connection.query.filter(
        db.and_(
            Connection.status == "accepted",
            db.or_(Connection.requester_id == g.user.id, Connection.receiver_id == g.user.id),
        )
    ).all()

    return render_template("connections.html", pending_received=pending_received, accepted=accepted)


@connection_bp.post("/connections/request/<int:receiver_id>")
@login_required
def send_request(receiver_id: int):
    if receiver_id == g.user.id:
        flash("You cannot connect with yourself.", "danger")
        return redirect(url_for("profile.view_profile", user_id=g.user.id))

    receiver = db.session.get(User, receiver_id)
    if not receiver:
        flash("User not found.", "danger")
        return redirect(url_for("post.feed"))

    existing = _get_connection_between(g.user.id, receiver_id)
    if existing:
        flash("A connection or request already exists.", "info")
        return redirect(url_for("profile.view_profile", user_id=receiver_id))

    conn = Connection(requester_id=g.user.id, receiver_id=receiver_id, status="pending")
    db.session.add(conn)

    # Notification: New connection request
    notif = Notification(
        user_id=receiver_id,
        notif_type="connection_request",
        message=f"{g.user.name} sent you a connection request.",
        actor_user_id=g.user.id,
        is_read=False,
    )
    db.session.add(notif)

    db.session.commit()
    flash("Connection request sent.", "success")
    return redirect(url_for("profile.view_profile", user_id=receiver_id))


@connection_bp.post("/connections/<int:connection_id>/accept")
@login_required
def accept_request(connection_id: int):
    conn = db.session.get(Connection, connection_id)
    if not conn or conn.receiver_id != g.user.id:
        flash("Connection request not found.", "danger")
        return redirect(url_for("connection.connections_page"))

    conn.status = "accepted"
    db.session.commit()
    flash("Connection request accepted.", "success")
    return redirect(url_for("connection.connections_page"))


@connection_bp.post("/connections/<int:connection_id>/reject")
@login_required
def reject_request(connection_id: int):
    conn = db.session.get(Connection, connection_id)
    if not conn or conn.receiver_id != g.user.id:
        flash("Connection request not found.", "danger")
        return redirect(url_for("connection.connections_page"))

    db.session.delete(conn)
    db.session.commit()
    flash("Connection request rejected.", "info")
    return redirect(url_for("connection.connections_page"))

