"""Milestone 3 & 6: Flask-compatible backend API and dashboard server."""

from __future__ import annotations

import argparse
import json
import mimetypes
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.analysis.analysis import (
    analyze_relationship,
    answer_problem_statements,
    calculate_category_counts,
    calculate_numeric_summary,
    filter_dataset,
    get_filter_options,
    get_gaming_rankings,
    get_overview_kpis,
    get_user_records,
)
from backend.functions.helper_functions import (
    CHARTS_OUTPUT_DIR,
    CLEANED_DATA_PATH,
    RAW_DATA_PATH,
    configure_pandas,
    load_dataset,
)
from backend.preprocessing.clean_data import check_data_quality, preprocess_data, validate_scope

FRONTEND_DIR = PROJECT_ROOT / "frontend"
SCOPE_NOTE = (
    "Findings describe only rows U0001 to U0010 (10 records from 1,000 CSV records; "
    "8 numeric & 6 non-numeric columns). Associations do not prove cause and effect "
    "and are not generalized to all gamers or students."
)


def ensure_pipeline_ready() -> None:
    """Configure Pandas and ensure cleaned 10-row CSV and Matplotlib charts exist."""
    configure_pandas()
    if not CLEANED_DATA_PATH.exists():
        preprocess_data(RAW_DATA_PATH, CLEANED_DATA_PATH)
    expected_chart = CHARTS_OUTPUT_DIR / "gaming_vs_sleep_comparison.png"
    if not expected_chart.exists():
        from backend.visualization.charts import create_visualizations
        create_visualizations(CLEANED_DATA_PATH, CHARTS_OUTPUT_DIR)


def build_dashboard_payload(
    occupation: str = "All",
    game_type: str = "All",
    gaming_time: str = "All",
    impact: str = "All",
) -> dict[str, object]:
    """Assemble the complete JSON payload for the dashboard API."""
    ensure_pipeline_ready()
    df = load_dataset(CLEANED_DATA_PATH)
    filtered = filter_dataset(
        df,
        occupation=occupation,
        game_type=game_type,
        gaming_time=gaming_time,
        impact=impact,
    )
    return {
        "filters": get_filter_options(df),
        "active_filters": {
            "occupation": occupation,
            "game_type": game_type,
            "gaming_time": gaming_time,
            "impact": impact,
        },
        "scope": validate_scope(df),
        "data_quality": check_data_quality(df),
        "scope_note": SCOPE_NOTE,
        "overview": get_overview_kpis(filtered),
        "numeric_summary": calculate_numeric_summary(filtered),
        "category_counts": calculate_category_counts(filtered),
        "relationships": analyze_relationship(filtered),
        "rankings": get_gaming_rankings(filtered),
        "problem_statements": answer_problem_statements(filtered),
        "records": get_user_records(filtered),
    }


def run_pipeline_refresh() -> dict[str, object]:
    """Execute Milestone 4 preprocessing and Matplotlib chart generation."""
    from backend.visualization.charts import create_visualizations
    _, report = preprocess_data(RAW_DATA_PATH, CLEANED_DATA_PATH)
    charts = create_visualizations(CLEANED_DATA_PATH, CHARTS_OUTPUT_DIR)
    return {
        "status": "refreshed",
        "scope": report["scope"],
        "quality_after": report["quality_after"],
        "charts_generated": list(charts.keys()),
    }


def create_flask_app():
    """Create and configure a Flask application when Flask is installed."""
    from flask import Flask, jsonify, request, send_from_directory

    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")

    @app.get("/api/health")
    def api_health():
        return jsonify({"status": "ok", "backend": "flask", "dataset_ready": CLEANED_DATA_PATH.exists()})

    @app.get("/api/dashboard")
    def api_dashboard():
        payload = build_dashboard_payload(
            occupation=request.args.get("occupation", "All"),
            game_type=request.args.get("game_type", "All"),
            gaming_time=request.args.get("gaming_time", "All"),
            impact=request.args.get("impact", "All"),
        )
        return jsonify(payload)

    @app.get("/api/charts/<path:filename>")
    def api_chart(filename: str):
        return send_from_directory(str(CHARTS_OUTPUT_DIR), Path(filename).name)

    @app.post("/api/pipeline/refresh")
    def api_refresh():
        return jsonify(run_pipeline_refresh())

    @app.get("/")
    def index():
        return send_from_directory(str(FRONTEND_DIR), "index.html")

    return app


class AnalyticsRequestHandler(BaseHTTPRequestHandler):
    """Built-in HTTP handler fallback when Flask is not installed in the environment."""

    server_version = "GamingProductivityHTTP/1.0"

    def log_message(self, format: str, *args: object) -> None:
        sys.stdout.write(f"[API] {self.address_string()} - {format % args}\n")

    def _send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, payload: object, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path: Path) -> None:
        if not file_path.exists() or not file_path.is_file():
            self._send_json({"error": f"File not found: {file_path.name}"}, HTTPStatus.NOT_FOUND)
            return
        mime_type, _ = mimetypes.guess_type(str(file_path))
        if file_path.suffix == ".js":
            mime_type = "application/javascript; charset=utf-8"
        elif file_path.suffix == ".css":
            mime_type = "text/css; charset=utf-8"
        elif file_path.suffix == ".html":
            mime_type = "text/html; charset=utf-8"
        content = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self._send_cors_headers()
        self.send_header("Content-Type", mime_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == "/api/health":
            self._send_json({"status": "ok", "backend": "stdlib", "dataset_ready": CLEANED_DATA_PATH.exists()})
            return

        if path == "/api/dashboard":
            payload = build_dashboard_payload(
                occupation=params.get("occupation", ["All"])[0],
                game_type=params.get("game_type", ["All"])[0],
                gaming_time=params.get("gaming_time", ["All"])[0],
                impact=params.get("impact", ["All"])[0],
            )
            self._send_json(payload)
            return

        if path.startswith("/api/charts/"):
            ensure_pipeline_ready()
            chart_name = Path(path).name
            chart_path = (CHARTS_OUTPUT_DIR / chart_name).resolve()
            if chart_path.parent != CHARTS_OUTPUT_DIR.resolve():
                self._send_json({"error": "Invalid chart path"}, HTTPStatus.BAD_REQUEST)
                return
            self._send_file(chart_path)
            return

        if path in ("/", "/index.html"):
            self._send_file(FRONTEND_DIR / "index.html")
            return

        candidate = (FRONTEND_DIR / path.lstrip("/")).resolve()
        if candidate.parent == FRONTEND_DIR.resolve() and candidate.exists():
            self._send_file(candidate)
            return

        self._send_json({"error": f"Unknown route: {path}"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/pipeline/refresh":
            self._send_json(run_pipeline_refresh())
            return
        self._send_json({"error": f"Unknown route: {parsed.path}"}, HTTPStatus.NOT_FOUND)


def run_server(host: str = "127.0.0.1", port: int = 5000) -> None:
    """Start the Flask server if installed, otherwise start the built-in HTTP server."""
    ensure_pipeline_ready()
    try:
        flask_app = create_flask_app()
        print(f"Gaming Behavior & Productivity Analytics (Flask) running at http://{host}:{port}")
        flask_app.run(host=host, port=port, debug=False)
    except ImportError:
        server = ThreadingHTTPServer((host, port), AnalyticsRequestHandler)
        print(f"Gaming Behavior & Productivity Analytics (HTTP server) running at http://{host}:{port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")
        finally:
            server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Gaming Behavior & Productivity Analytics server.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=5000, help="Port to listen on (default: 5000)")
    args = parser.parse_args()
    run_server(host=args.host, port=args.port)
