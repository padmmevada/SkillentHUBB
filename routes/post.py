from __future__ import annotations

from datetime import datetime

from flask import Blueprint, flash, g, jsonify, redirect, render_template, request, url_for

from models import Comment, Like, Notification, Post, User, db
from routes.auth import login_required

post_bp = Blueprint("post", __name__)


@post_bp.get("/")
@login_required
def feed():
    posts = Post.query.order_by(Post.created_at.desc()).all()

    liked_post_ids = set()
    if g.user:
        liked_post_ids = {like.post_id for like in Like.query.filter_by(user_id=g.user.id).all()}

    like_counts = {
        row[0]: row[1]
        for row in db.session.query(Like.post_id, db.func.count(Like.id)).group_by(Like.post_id).all()
    }
    comment_counts = {
        row[0]: row[1]
        for row in db.session.query(Comment.post_id, db.func.count(Comment.id)).group_by(Comment.post_id).all()
    }

    return render_template(
        "feed.html",
        posts=posts,
        liked_post_ids=liked_post_ids,
        like_counts=like_counts,
        comment_counts=comment_counts,
    )


@post_bp.post("/posts")
@login_required
def create_post():
    content = (request.form.get("content") or "").strip()
    if not content:
        flash("Post content cannot be empty.", "danger")
        return redirect(url_for("post.feed"))

    post = Post(content=content, author_id=g.user.id, created_at=datetime.utcnow())
    db.session.add(post)
    db.session.commit()

    flash("Post created.", "success")
    return redirect(url_for("post.feed"))


@post_bp.post("/posts/<int:post_id>/like")
@login_required
def toggle_like(post_id: int):
    post = db.session.get(Post, post_id)
    if not post:
        return jsonify({"ok": False, "error": "Post not found"}), 404

    existing = Like.query.filter_by(user_id=g.user.id, post_id=post_id).first()

    liked_now = False
    if existing:
        db.session.delete(existing)
        liked_now = False
    else:
        db.session.add(Like(user_id=g.user.id, post_id=post_id))
        liked_now = True

        # Notification: Post liked (avoid notifying yourself)
        if post.author_id != g.user.id:
            actor = g.user.name
            notif = Notification(
                user_id=post.author_id,
                notif_type="post_liked",
                message=f"{actor} liked your post.",
                actor_user_id=g.user.id,
                post_id=post.id,
                is_read=False,
            )
            db.session.add(notif)

    db.session.commit()

    likes_count = Like.query.filter_by(post_id=post_id).count()
    return jsonify({"ok": True, "liked": liked_now, "likes_count": likes_count})


@post_bp.post("/posts/<int:post_id>/comment")
@login_required
def add_comment(post_id: int):
    post = db.session.get(Post, post_id)
    if not post:
        return jsonify({"ok": False, "error": "Post not found"}), 404

    content = (request.form.get("content") or "").strip()
    if not content:
        return jsonify({"ok": False, "error": "Comment cannot be empty"}), 400

    comment = Comment(content=content, user_id=g.user.id, post_id=post_id)
    db.session.add(comment)

    # Notification: New comment (avoid notifying yourself)
    if post.author_id != g.user.id:
        notif = Notification(
            user_id=post.author_id,
            notif_type="new_comment",
            message=f"{g.user.name} commented on your post.",
            actor_user_id=g.user.id,
            post_id=post.id,
            is_read=False,
        )
        db.session.add(notif)

    db.session.commit()

    author = db.session.get(User, comment.user_id)
    comments_count = Comment.query.filter_by(post_id=post_id).count()

    return jsonify(
        {
            "ok": True,
            "comment": {
                "id": comment.id,
                "author_name": author.name if author else "User",
                "content": comment.content,
                "created_at": comment.created_at.strftime("%Y-%m-%d %H:%M"),
            },
            "comments_count": comments_count,
        }
    )

