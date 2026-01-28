from __future__ import annotations

from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    headline = db.Column(db.String(200), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    profile_picture = db.Column(db.String(300), nullable=True)  # relative path under static/

    # Auth
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    posts = db.relationship("Post", back_populates="author", cascade="all,delete-orphan")
    likes = db.relationship("Like", back_populates="user", cascade="all,delete-orphan")
    comments = db.relationship("Comment", back_populates="user", cascade="all,delete-orphan")

    experiences = db.relationship(
        "Experience", back_populates="user", cascade="all,delete-orphan", order_by="Experience.start_date.desc()"
    )
    educations = db.relationship(
        "Education", back_populates="user", cascade="all,delete-orphan", order_by="Education.start_date.desc()"
    )

    notifications = db.relationship(
        "Notification",
        back_populates="user",
        cascade="all,delete-orphan",
        order_by="Notification.created_at.desc()",
        foreign_keys="Notification.user_id",
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r}>"


class Post(db.Model):
    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    author = db.relationship("User", back_populates="posts")

    likes = db.relationship("Like", back_populates="post", cascade="all,delete-orphan")
    comments = db.relationship("Comment", back_populates="post", cascade="all,delete-orphan")

    def __repr__(self) -> str:
        return f"<Post id={self.id} author_id={self.author_id}>"


class Like(db.Model):
    __tablename__ = "likes"

    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False, index=True)

    user = db.relationship("User", back_populates="likes")
    post = db.relationship("Post", back_populates="likes")

    __table_args__ = (db.UniqueConstraint("user_id", "post_id", name="uq_likes_user_post"),)

    def __repr__(self) -> str:
        return f"<Like user_id={self.user_id} post_id={self.post_id}>"


class Comment(db.Model):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False, index=True)

    user = db.relationship("User", back_populates="comments")
    post = db.relationship("Post", back_populates="comments")

    def __repr__(self) -> str:
        return f"<Comment id={self.id} user_id={self.user_id} post_id={self.post_id}>"


class Connection(db.Model):
    """
    A simple directed connection request:
    - requester -> receiver
    status: "pending" or "accepted"

    If accepted, we treat them as connected (mutual) by checking either direction.
    """

    __tablename__ = "connections"

    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    receiver_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    requester = db.relationship("User", foreign_keys=[requester_id], backref="sent_requests")
    receiver = db.relationship("User", foreign_keys=[receiver_id], backref="received_requests")

    __table_args__ = (
        db.CheckConstraint("status IN ('pending','accepted')", name="ck_connections_status"),
        db.UniqueConstraint("requester_id", "receiver_id", name="uq_connections_pair"),
    )

    def __repr__(self) -> str:
        return f"<Connection {self.requester_id}->{self.receiver_id} status={self.status}>"


class Experience(db.Model):
    __tablename__ = "experiences"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    title = db.Column(db.String(120), nullable=False)
    company = db.Column(db.String(120), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)
    description = db.Column(db.Text, nullable=True)

    user = db.relationship("User", back_populates="experiences")

    def __repr__(self) -> str:
        return f"<Experience id={self.id} user_id={self.user_id}>"


class Education(db.Model):
    __tablename__ = "educations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    school = db.Column(db.String(160), nullable=False)
    degree = db.Column(db.String(160), nullable=True)
    field_of_study = db.Column(db.String(160), nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)
    description = db.Column(db.Text, nullable=True)

    user = db.relationship("User", back_populates="educations")

    def __repr__(self) -> str:
        return f"<Education id={self.id} user_id={self.user_id}>"


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    # Basic types required by scope
    # - connection_request
    # - post_liked
    # - new_comment
    notif_type = db.Column(db.String(40), nullable=False, index=True)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Optional references (helps build links in UI)
    actor_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=True)

    user = db.relationship("User", back_populates="notifications", foreign_keys=[user_id])
    actor = db.relationship("User", foreign_keys=[actor_user_id])
    post = db.relationship("Post", foreign_keys=[post_id])

    def __repr__(self) -> str:
        return f"<Notification id={self.id} user_id={self.user_id} type={self.notif_type}>"

