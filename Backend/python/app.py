from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, redirect, request, send_from_directory

from Backend.database.manager import DatabaseManager
from Backend.python.services import InvalidState, finance_summary, validate_state


ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "Frontend"
SEED_FILE = FRONTEND / "JS" / "seed.json"


def load_seed() -> dict[str, Any]:
    return json.loads(SEED_FILE.read_text(encoding="utf-8"))


def create_app(storage: DatabaseManager | None = None) -> Flask:
    application = Flask(__name__, static_folder=None)
    database = storage or DatabaseManager()

    @application.get("/")
    def home():
        return redirect("/Frontend/HTML/index.html")

    @application.get("/index.html")
    def root_index():
        return redirect("/Frontend/HTML/index.html")

    @application.get("/Frontend/<path:filename>")
    def frontend_files(filename: str):
        return send_from_directory(FRONTEND, filename)

    @application.get("/manifest.json")
    def manifest():
        return send_from_directory(ROOT, "manifest.json")

    @application.get("/sw.js")
    def service_worker():
        response = send_from_directory(ROOT, "sw.js")
        response.headers["Service-Worker-Allowed"] = "/"
        return response

    @application.get("/api/state")
    def read_state():
        saved = database.get_state()
        return jsonify({"initialized": saved is not None, "state": saved or load_seed()})

    @application.put("/api/state")
    def write_state():
        payload = request.get_json(silent=False)
        if not isinstance(payload, dict) or "state" not in payload:
            return jsonify({"error": "Se esperaba un objeto con el campo 'state'."}), 400
        state = validate_state(payload["state"])
        database.save_state(state)
        return jsonify({"ok": True})

    @application.get("/api/finance/<month>")
    def read_finance(month: str):
        state = database.get_state() or load_seed()
        return jsonify(finance_summary(state, month))

    @application.errorhandler(InvalidState)
    def invalid_state(error: InvalidState):
        return jsonify({"error": str(error)}), 400

    return application


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False)
