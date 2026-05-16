from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from flask import Flask, jsonify, render_template, request


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml_model.service import WeatherMLService  # noqa: E402


FRONTEND_DIR = REPO_ROOT / "frontend"
DATASET_PATH = REPO_ROOT / "dataset" / "weather_data.csv"


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=str(FRONTEND_DIR / "templates"),
        static_folder=str(FRONTEND_DIR / "static"),
    )

    ml_service = WeatherMLService(dataset_path=DATASET_PATH)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/metadata")
    def metadata():
        return jsonify(ml_service.get_metadata())

    @app.get("/api/dashboard")
    def dashboard():
        city = (request.args.get("city") or "").strip()
        season = (request.args.get("season") or "").strip()
        date_str = (request.args.get("date") or "").strip()
        days = int(request.args.get("days") or "7")

        if not city:
            return jsonify({"error": "Missing required query param: city"}), 400
        if not season:
            return jsonify({"error": "Missing required query param: season"}), 400

        selected_date = None
        if date_str:
            try:
                selected_date = date.fromisoformat(date_str)
            except ValueError:
                return jsonify({"error": "Invalid date. Use YYYY-MM-DD."}), 400

        payload = ml_service.get_dashboard_payload(city=city, season=season, selected_date=selected_date, days=days)
        return jsonify(payload)

    return app


if __name__ == "__main__":
    app = create_app()
    # Keep `use_reloader=False` so the process stays stable when launched from scripts/Start-Process.
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
