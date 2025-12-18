# pyright: reportMissingModuleSource=false
# backend/app.py

from flask import Flask, send_from_directory, jsonify
import os
from pathlib import Path
import logging
from typing import Callable, Optional

# ---------------------------------------------------------
# load config
# ---------------------------------------------------------
try:
    from .config import BASE_DIR, SERVER_HOST, SERVER_PORT
except Exception:
    from backend.config import BASE_DIR, SERVER_HOST, SERVER_PORT

# ---------------------------------------------------------
# Optional CORS support (SAFE + Pylance-friendly)
# ---------------------------------------------------------
CORS_FUNC: Optional[Callable] = None

try:
    from flask_cors import CORS as _CORS
    CORS_FUNC = _CORS
except ImportError:
    CORS_FUNC = None


# ---------------------------------------------------------
# Helper: find frontend folder
# ---------------------------------------------------------
def _find_frontend_folder():
    cand = [
        Path(BASE_DIR) / "Frontend",
        Path(BASE_DIR) / "frontend",
        Path(__file__).resolve().parents[1] / "Frontend",
        Path(__file__).resolve().parents[1] / "frontend",
        Path.cwd() / "Frontend",
        Path.cwd() / "frontend",
    ]
    for p in cand:
        if p.exists() and p.is_dir():
            return p
    return None


# ---------------------------------------------------------
# App factory
# ---------------------------------------------------------
def create_app():
    frontend_folder = _find_frontend_folder()
    static_folder = str(frontend_folder) if frontend_folder else None

    app = Flask(
        __name__,
        static_folder=static_folder,
        static_url_path=""
    )

    # Enable CORS if available
    if CORS_FUNC is not None:
        CORS_FUNC(app)
    else:
        app.logger.warning(
            "flask-cors not installed — CORS disabled. "
            "Install with `pip install flask-cors` if needed."
        )

    # logging
    logging.basicConfig(level=logging.INFO)
    app.logger.setLevel(logging.INFO)

    # register routes
    try:
        from .routes import register_routes
        register_routes(app)
        app.logger.info("Registered routes via register_routes")
    except Exception:
        app.logger.debug(
            "register_routes failed, trying api blueprint fallback",
            exc_info=True
        )
        try:
            from .routes.api_routes import api_bp
            app.register_blueprint(api_bp)
            app.logger.info("Registered api_bp fallback")
        except Exception:
            app.logger.debug(
                "No backend routes registered",
                exc_info=True
            )

    # serve frontend
    if frontend_folder:
        @app.route("/")
        def index():
            return send_from_directory(str(frontend_folder), "index.html")

        @app.route("/<path:filename>")
        def serve_static(filename):
            return send_from_directory(str(frontend_folder), filename)

    # health check
    @app.route("/_ping")
    def ping():
        return jsonify({"status": "ok"})

    return app


# ---------------------------------------------------------
# Run server
# ---------------------------------------------------------
if __name__ == "__main__":
    app = create_app()
    debug_env = os.getenv("FLASK_DEBUG", "1").lower()
    debug = debug_env in ("1", "true", "yes", "on")
    app.logger.info(
        "Starting server - host=%s port=%s debug=%s",
        SERVER_HOST, SERVER_PORT, debug
    )
    app.run(host=SERVER_HOST, port=SERVER_PORT, debug=debug)
