import os, re
from flask import Blueprint, request, session, current_app, send_from_directory
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
from extensions import db
from models import User, Category, Complaint, History, STATUSES
from utils import ok, fail, current_user, roles_required, check_csrf
import services as svc

api = Blueprint("api", __name__, url_prefix="/api")
CSRF_EXEMPT = {"api.login", "api.register"}

@api.before_request
def csrf_guard():
    if request.method in ("POST", "PATCH", "PUT", "DELETE") and request.endpoint not in CSRF_EXEMPT and not check_csrf():
        return fail("Invalid or missing CSRF token", 403)

def me_dict(u): return {"id": u.id, "name": u.name, "role": u.role, "csrf_token": session.get("csrf")}
def text(name, max_len, required=False, errors=None):
    v = (request.form.get(name) if request.form else (request.get_json(silent=True) or {}).get(name)) or ""
    v = str(v).strip()
    if required and not v: errors[name] = "This field is required"
    elif len(v) > max_len: errors[name] = f"Must be at most {max_len} characters"
    return v

# ---------------- auth
@api.post("/auth/register")
def register():
    errors = {}
    name, phone = text("name", 100, True, errors), re.sub(r"[\s-]", "", text("phone", 20, True, errors))
    pw = (request.get_json(silent=True) or {}).get("password") or ""
    if phone and not re.fullmatch(r"\+?\d{10,14}", phone): errors["phone"] = "Enter a valid phone number"
    if len(pw) < 8: errors["password"] = "Password must be at least 8 characters"
    if errors: return fail("Validation failed", 400, errors)
    if User.query.filter_by(phone=phone).first(): return fail("Account already exists", 409, {"phone": "This phone number is already registered"})
    db.session.add(User(name=name, phone=phone, password_hash=generate_password_hash(pw), role="villager"))  # role is never client-controlled
    db.session.commit()
    return ok(None, "Registered successfully", 201)

@api.post("/auth/login")
def login():
    b = request.get_json(silent=True) or {}
    u = User.query.filter_by(phone=re.sub(r"[\s-]", "", str(b.get("phone", "")))).first()
    if not u or not u.is_active or not check_password_hash(u.password_hash, str(b.get("password", ""))):
        return fail("Invalid phone number or password", 401)
    session.clear(); session["uid"] = u.id; session["csrf"] = secrets.token_hex(16)
    return ok(me_dict(u), "Logged in")

@api.post("/auth/logout")
@roles_required()
def logout(u):
    session.clear(); return ok(None, "Logged out")

@api.get("/auth/me")
@roles_required()
def me(u): return ok(me_dict(u))

@api.get("/categories")
def categories():
    return ok([{"id": c.id, "name": c.name} for c in Category.query.filter_by(is_active=True).order_by(Category.id)])

# ---------------- complaints
@api.post("/complaints")
@roles_required("villager")
def create_complaint(u):
    errors = {}
    desc = text("description", 2000, True, errors)
    loc = text("location_text", 255, errors=errors)
    cat = Category.query.filter_by(id=request.form.get("category_id", type=int), is_active=True).first()
    if not cat: errors["category_id"] = "Choose a valid category"
    lat_s, lon_s = request.form.get("latitude", "").strip(), request.form.get("longitude", "").strip()
    lat = lon = None
    if lat_s or lon_s:
        try:
            lat, lon = float(lat_s), float(lon_s)
            if not (-90 <= lat <= 90 and -180 <= lon <= 180): raise ValueError
        except ValueError: errors["latitude"] = "Latitude and longitude must both be valid coordinates"
    if not (lat_s or lon_s or loc): errors["location_text"] = "Enter a landmark or share your location"
    if errors: return fail("Validation failed", 400, errors)
    try: image = svc.save_image(request.files.get("image"))
    except OverflowError: return fail("Image is too large", 413)
    except ValueError as e: return fail(str(e), 415, {"image": str(e)})
    for _ in range(5):                                   # retry if two requests pick the same ID at once
        c = Complaint(complaint_id=svc.next_complaint_id(), user_id=u.id, category_id=cat.id, description=desc,
                      location_text=loc or None, latitude=lat, longitude=lon, image_path=image, status="Submitted")
        db.session.add(c); db.session.flush()
        db.session.add(History(complaint_pk=c.id, kind="status", to_status="Submitted", actor_id=u.id, is_public=True))
        try:
            db.session.commit()                          # complaint + first history row in one transaction
            return ok({"complaint_id": c.complaint_id, "status": c.status}, "Complaint submitted successfully", 201)
        except IntegrityError:
            db.session.rollback()
        except Exception:
            db.session.rollback(); svc.delete_image(image); raise
    svc.delete_image(image)
    return fail("Could not create complaint, please try again", 500)

@api.get("/complaints/my")
@roles_required("villager")
def my_complaints(u):
    q = Complaint.query.filter_by(user_id=u.id).order_by(Complaint.id.desc())
    return ok([svc.complaint_dict(c, u) for c in q])

def load_viewable(u, pk):
    c = db.session.get(Complaint, pk)
    return c if c and svc.can_view(u, c) else None       # 404 for both missing and forbidden (no ID probing)

@api.get("/complaints/<int:pk>")
@roles_required()
def complaint_detail(u, pk):
    c = load_viewable(u, pk)
    return ok(svc.complaint_dict(c, u)) if c else fail("Complaint not found", 404)

def send_upload(name): return send_from_directory(current_app.config["UPLOAD_FOLDER"], name, max_age=0)

@api.get("/complaints/<int:cid>/image")                 # extra endpoint: authorized image retrieval
@roles_required()
def complaint_image(u, cid):
    c = load_viewable(u, cid)
    return send_upload(c.image_path) if c and c.image_path else fail("Image not found", 404)

@api.get("/history/<int:hid>/image")                    # staff/admin progress photos
@roles_required("admin", "staff")
def history_image(u, hid):
    h = db.session.get(History, hid)
    c = db.session.get(Complaint, h.complaint_pk) if h else None
    return send_upload(h.image_path) if h and h.image_path and svc.can_view(u, c) else fail("Image not found", 404)

@api.get("/tracking/<complaint_id>")
def tracking(complaint_id):
    c = Complaint.query.filter_by(complaint_id=complaint_id.strip().upper()).first()
    return ok(svc.tracking_dict(c)) if c else fail("No complaint found with that ID", 404)

# ---------------- admin
@api.get("/admin/complaints")
@roles_required("admin")
def admin_list(u):
    q = Complaint.query
    status, cat, loc = request.args.get("status"), request.args.get("category_id", type=int), request.args.get("location", "").strip()
    if status:
        if status not in STATUSES: return fail("Unknown status", 400)
        q = q.filter_by(status=status)
    if cat: q = q.filter_by(category_id=cat)
    if loc: q = q.filter(Complaint.location_text.like(f"%{loc}%"))
    page, per = max(request.args.get("page", 1, int), 1), min(max(request.args.get("per_page", 20, int), 1), 100)
    return ok([svc.complaint_dict(c, u) for c in q.order_by(Complaint.id.desc()).offset((page - 1) * per).limit(per)])

@api.patch("/admin/complaints/<int:pk>/status")
@roles_required("admin")
def admin_status(u, pk):
    c = db.session.get(Complaint, pk)
    if not c: return fail("Complaint not found", 404)
    b = request.get_json(silent=True) or {}
    remarks = str(b.get("remarks") or "")
    if len(remarks) > 1000: return fail("Validation failed", 400, {"remarks": "Must be at most 1000 characters"})
    try: svc.change_status(c, b.get("status"), u, remarks, public=True)   # admin remarks on status changes are public
    except ValueError as e: return fail(str(e), 400, {"status": str(e)})
    db.session.commit()
    return ok({"complaint_id": c.complaint_id, "status": c.status}, "Status updated")

@api.post("/admin/complaints/<int:pk>/assign")
@roles_required("admin")
def admin_assign(u, pk):
    c = db.session.get(Complaint, pk)
    if not c: return fail("Complaint not found", 404)
    b = request.get_json(silent=True) or {}
    try: sid = int(b.get("staff_id"))
    except (TypeError, ValueError): return fail("Validation failed", 400, {"staff_id": "Enter a valid staff user ID"})
    staff = db.session.get(User, sid)
    if not staff or staff.role != "staff" or not staff.is_active: return fail("Validation failed", 400, {"staff_id": "No active staff member with this ID"})
    if c.status not in ("Under Review", "Assigned", "In Progress"):
        return fail("Verify the complaint (set it to Under Review) before assigning", 409)
    c.assigned_to, c.authority = staff.id, (str(b.get("authority") or "").strip()[:150] or c.authority)
    db.session.add(History(complaint_pk=c.id, kind="assignment", remarks=str(b.get("remarks") or "")[:1000] or None, actor_id=u.id, is_public=False))
    if c.status == "Under Review": svc.change_status(c, "Assigned", u, "", public=True)
    db.session.commit()
    return ok({"complaint_id": c.complaint_id, "status": c.status}, "Complaint assigned")

@api.get("/admin/reports")
@roles_required("admin")
def reports(u):
    by_s = dict(db.session.query(Complaint.status, func.count()).group_by(Complaint.status).all())
    by_c = dict(db.session.query(Category.name, func.count(Complaint.id)).outerjoin(Complaint).group_by(Category.name).all())
    return ok({"total": sum(by_s.values()), "by_status": {s: by_s.get(s, 0) for s in STATUSES}, "by_category": by_c})

# ---------------- staff
@api.get("/staff/complaints")
@roles_required("staff")
def staff_list(u):
    q = Complaint.query.filter_by(assigned_to=u.id).order_by(Complaint.id.desc())
    return ok([svc.complaint_dict(c, u) for c in q])

@api.post("/staff/complaints/<int:pk>/updates")
@roles_required("staff", "admin")
def staff_update(u, pk):
    c = db.session.get(Complaint, pk)
    if not c or not (u.role == "admin" or c.assigned_to == u.id): return fail("Complaint not found", 404)
    errors = {}
    remarks = text("remarks", 1000, True, errors)
    if errors: return fail("Validation failed", 400, errors)
    if c.status in ("Resolved", "Rejected"): return fail("This complaint is already closed", 409)
    try: image = svc.save_image(request.files.get("image"))
    except OverflowError: return fail("Image is too large", 413)
    except ValueError as e: return fail(str(e), 415, {"image": str(e)})
    try:
        if c.status == "Assigned": svc.change_status(c, "In Progress", u, "", public=True)
        recommend = request.form.get("recommend_resolution") in ("true", "on", "1")
        db.session.add(History(complaint_pk=c.id, kind="recommendation" if recommend else "progress", remarks=remarks,
                               actor_id=u.id, image_path=image, is_public=False))
        db.session.commit()
    except Exception:
        db.session.rollback(); svc.delete_image(image); raise
    return ok({"complaint_id": c.complaint_id, "status": c.status}, "Update added", 201)
