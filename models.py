from datetime import datetime
from extensions import db

ROLES = ("villager", "admin", "staff")
STATUSES = ["Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Rejected", "Needs More Information"]

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="villager")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

class Complaint(db.Model):
    __tablename__ = "complaints"
    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location_text = db.Column(db.String(255))
    latitude = db.Column(db.Numeric(9, 6))
    longitude = db.Column(db.Numeric(9, 6))
    image_path = db.Column(db.String(100))            # server-generated filename only
    status = db.Column(db.String(30), nullable=False, default="Submitted", index=True)
    assigned_to = db.Column(db.Integer, db.ForeignKey("users.id"), index=True)
    authority = db.Column(db.String(150))             # responsible authority chosen by admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    category = db.relationship("Category")
    owner = db.relationship("User", foreign_keys=[user_id])
    history = db.relationship("History", order_by="History.id", cascade="all, delete-orphan")

class History(db.Model):
    """kind: status | assignment | progress | recommendation. Only is_public status rows show remarks publicly."""
    __tablename__ = "status_history"
    id = db.Column(db.Integer, primary_key=True)
    complaint_pk = db.Column(db.Integer, db.ForeignKey("complaints.id"), nullable=False, index=True)
    kind = db.Column(db.String(20), nullable=False, default="status")
    from_status = db.Column(db.String(30))
    to_status = db.Column(db.String(30))
    remarks = db.Column(db.Text)
    actor_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    image_path = db.Column(db.String(100))
    is_public = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
