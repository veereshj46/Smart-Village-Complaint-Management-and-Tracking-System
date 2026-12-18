import click
from flask import Flask
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from werkzeug.security import generate_password_hash
from config import Config
from extensions import db
from models import User, Category
from utils import fail

CATEGORIES = ["Damaged Roads", "Drinking Water Supply", "Drainage and Sewage", "Garbage Collection", "Streetlight Problems", "Electricity Problems"]

def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    if not app.config.get("SECRET_KEY") or not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError("Set SECRET_KEY and DATABASE_URL (see .env.example)")
    db.init_app(app)
    # Exact origin only (never "*") because cookies are sent.
    CORS(app, resources={r"/api/*": {"origins": app.config["FRONTEND_ORIGIN"]}}, supports_credentials=True,
         allow_headers=["Content-Type", "X-CSRF-Token"], methods=["GET", "POST", "PATCH", "OPTIONS"])
    from routes import api
    app.register_blueprint(api)

    @app.errorhandler(HTTPException)
    def http_err(e):
        msgs = {413: "Upload is too large", 404: "Not found", 405: "Method not allowed"}
        return fail(msgs.get(e.code, e.name), e.code)
    @app.errorhandler(Exception)
    def any_err(e):                      # never leak stack traces or SQL to the browser
        app.logger.exception("Unhandled error")
        db.session.rollback()
        return fail("Something went wrong on the server", 500)

    @app.cli.command("init-db")
    def init_db():
        """Create tables and seed the six categories."""
        db.create_all()
        for n in CATEGORIES:
            if not Category.query.filter_by(name=n).first(): db.session.add(Category(name=n))
        db.session.commit(); click.echo("Database ready.")

    @app.cli.command("create-user")
    @click.option("--role", type=click.Choice(["admin", "staff"]), required=True)
    @click.option("--name", prompt=True)
    @click.option("--phone", prompt=True)
    @click.password_option()
    def create_user(role, name, phone, password):
        """Controlled way to provision admin/staff accounts."""
        db.session.add(User(name=name, phone=phone, password_hash=generate_password_hash(password), role=role))
        db.session.commit(); click.echo(f"Created {role}.")
    return app

app = create_app() if Config.SECRET_KEY and Config.SQLALCHEMY_DATABASE_URI else None
