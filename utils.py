import hmac
from functools import wraps
from flask import jsonify, session, request
from extensions import db
from models import User

def ok(data=None, message="OK", code=200):
    return jsonify({"success": True, "message": message, "data": data}), code

def fail(message, code=400, errors=None):
    body = {"success": False, "message": message}
    if errors: body["errors"] = errors
    return jsonify(body), code

def current_user():
    uid = session.get("uid")
    u = db.session.get(User, uid) if uid else None
    return u if u and u.is_active else None

def roles_required(*roles):
    """Authenticated + (optionally) one of the roles. Enforced on the server for every protected route."""
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            u = current_user()
            if not u: return fail("Please log in", 401)
            if roles and u.role not in roles: return fail("You do not have permission", 403)
            return fn(u, *a, **kw)
        return wrapper
    return deco

def check_csrf():
    """Session cookies need CSRF protection: state-changing calls must echo the token from /auth/me."""
    sent, real = request.headers.get("X-CSRF-Token", ""), session.get("csrf", "")
    return bool(real) and hmac.compare_digest(sent, real)
