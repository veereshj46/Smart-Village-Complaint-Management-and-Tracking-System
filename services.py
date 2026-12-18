import os, uuid
from datetime import datetime
from flask import current_app, url_for
from sqlalchemy import func
from extensions import db
from models import Complaint, History, STATUSES

# One place that defines allowed status transitions.
TRANSITIONS = {
    "Submitted": {"Under Review", "Rejected", "Needs More Information"},
    "Under Review": {"Assigned", "Rejected", "Needs More Information"},
    "Assigned": {"In Progress", "Under Review", "Rejected", "Needs More Information"},
    "In Progress": {"Resolved", "Assigned", "Needs More Information"},
    "Needs More Information": {"Under Review", "Rejected"},
    "Resolved": {"In Progress"},
    "Rejected": {"Under Review"},
}
REASON_REQUIRED = {"Rejected", "Needs More Information"}

def change_status(c, new, actor, remarks="", public=True):
    """Validates the transition, updates the complaint and writes a history row. Caller commits."""
    if new not in STATUSES: raise ValueError("Unknown status")
    if new not in TRANSITIONS.get(c.status, set()): raise ValueError(f"Cannot change from {c.status} to {new}")
    if new in REASON_REQUIRED and not remarks.strip(): raise ValueError("A reason is required for this status")
    db.session.add(History(complaint_pk=c.id, kind="status", from_status=c.status, to_status=new,
                           remarks=remarks.strip() or None, actor_id=actor.id, is_public=public))
    c.status = new

# ---- images: extension + real content (magic bytes) + size (size also capped by MAX_CONTENT_LENGTH)
MAGIC = {"jpg": b"\xff\xd8\xff", "png": b"\x89PNG\r\n\x1a\n"}
def save_image(f):
    """Returns a random server-side filename, None if no file, or raises ValueError('...')/OverflowError."""
    if not f or not f.filename: return None
    ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
    ext = "jpg" if ext == "jpeg" else ext
    if ext not in MAGIC: raise ValueError("Only JPG, JPEG or PNG images are allowed")
    data = f.read(current_app.config["MAX_CONTENT_LENGTH"] + 1)
    if len(data) > current_app.config["MAX_CONTENT_LENGTH"]: raise OverflowError
    if not data.startswith(MAGIC[ext]): raise ValueError("File content does not match an image")
    name = uuid.uuid4().hex + "." + ext                      # never use the client's filename
    os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
    with open(os.path.join(current_app.config["UPLOAD_FOLDER"], name), "wb") as out: out.write(data)
    return name

def delete_image(name):
    if name:
        try: os.remove(os.path.join(current_app.config["UPLOAD_FOLDER"], name))
        except OSError: pass

def next_complaint_id():
    prefix = f"SV-{datetime.utcnow().year}-"
    last = db.session.query(func.max(Complaint.complaint_id)).filter(Complaint.complaint_id.like(prefix + "%")).scalar()
    return f"{prefix}{(int(last.rsplit('-', 1)[1]) + 1 if last else 1):04d}"

# ---- serializers
def iso(d): return d.isoformat() + "Z" if d else None

def can_view(u, c):
    return u.role == "admin" or (u.role == "villager" and c.user_id == u.id) or (u.role == "staff" and c.assigned_to == u.id)

def complaint_dict(c, viewer):
    internal = viewer.role in ("admin", "staff")
    ups = []
    for h in c.history:
        if h.kind != "status" and not internal: continue      # villagers never see staff/admin internals
        ups.append({"kind": h.kind, "status": h.to_status if h.kind == "status" else None,
                    "remarks": h.remarks if (internal or h.is_public) else None, "created_at": iso(h.created_at),
                    "image_url": url_for("api.history_image", hid=h.id, _external=True) if (internal and h.image_path) else None})
    d = {"id": c.id, "complaint_id": c.complaint_id, "category_id": c.category_id, "category_name": c.category.name,
         "status": c.status, "description": c.description, "location_text": c.location_text,
         "latitude": str(c.latitude) if c.latitude is not None else None,
         "longitude": str(c.longitude) if c.longitude is not None else None,
         "image_url": url_for("api.complaint_image", cid=c.id, _external=True) if c.image_path else None,
         "created_at": iso(c.created_at), "updates": ups}
    if viewer.role == "admin": d.update(authority=c.authority, assigned_to=c.assigned_to, reporter_name=c.owner.name)
    return d

def tracking_dict(c):
    """Dedicated public serializer: no phone, no user, no image URL, no internal notes, no coordinates."""
    return {"complaint_id": c.complaint_id, "category_name": c.category.name, "status": c.status,
            "created_at": iso(c.created_at),
            "updates": [{"status": h.to_status, "remarks": h.remarks if h.is_public else None, "created_at": iso(h.created_at)}
                        for h in c.history if h.kind == "status"]}
