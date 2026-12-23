import os
import sqlite3

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from database.db import get_db_path, init_db
from repositories.contact_repository import ContactRepository
from routes.contact_routes import contacts_bp
from services.contact_service import ContactService
from services.validators import AppError


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)

    db_path = (
        test_config.get("DB_PATH")
        if test_config and "DB_PATH" in test_config
        else get_db_path()
    )
    app.config["DB_PATH"] = db_path
    if test_config:
        app.config.update(test_config)

    init_db(db_path)

    repository = ContactRepository(db_path=db_path)
    app.extensions["contact_service"] = ContactService(repository=repository)

    allowed_origins = os.environ.get(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    CORS(app, resources={r"/api/*": {"origins": [o.strip() for o in allowed_origins]}})

    app.register_blueprint(contacts_bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    static_dir = os.environ.get("STATIC_DIR") or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "frontend",
        "dist",
    )
    if os.path.isdir(static_dir):
        @app.route("/", defaults={"path": ""})
        @app.route("/<path:path>")
        def serve_frontend(path: str):
            target = os.path.join(static_dir, path)
            if path and os.path.isfile(target):
                return send_from_directory(static_dir, path)
            return send_from_directory(static_dir, "index.html")

    @app.errorhandler(AppError)
    def handle_app_error(err: AppError):
        body = {"error": err.message}
        if err.details:
            body["details"] = err.details
        return jsonify(body), err.status_code

    @app.errorhandler(sqlite3.IntegrityError)
    def handle_integrity_error(_err: sqlite3.IntegrityError):
        return (
            jsonify(
                {
                    "error": "A contact with this phone number already exists.",
                    "details": {"phone": "Phone number must be unique."},
                }
            ),
            409,
        )

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        return jsonify({"error": err.description}), err.code or 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(_err: Exception):
        app.logger.exception("Unhandled server error")
        return jsonify({"error": "Internal server error."}), 500

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    app.run(host="127.0.0.1", port=port, debug=debug)