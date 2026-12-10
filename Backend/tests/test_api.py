import tempfile
import unittest
from pathlib import Path

from Backend.database.manager import DatabaseManager
from Backend.python.app import create_app


class StateApiTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        storage = DatabaseManager(Path(self.directory.name) / "test.sqlite3")
        self.client = create_app(storage).test_client()

    def tearDown(self):
        self.directory.cleanup()

    def test_seed_load_save_and_finance_summary(self):
        response = self.client.get("/api/state")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json["initialized"])
        self.assertIn("tx", response.json["state"])

        state = {
            "saldo": 0,
            "g": {},
            "i": {},
            "tx": [{"id": 1, "f": "2026-12-10", "t": "G", "c": "Comida", "m": 10}],
            "h": [],
        }
        saved = self.client.put("/api/state", json={"state": state})
        self.assertEqual(saved.status_code, 200)

        read_back = self.client.get("/api/state")
        self.assertTrue(read_back.json["initialized"])
        self.assertEqual(read_back.json["state"]["tx"], state["tx"])
        summary = self.client.get("/api/finance/2026-12")
        self.assertEqual(summary.json["total_expenses"], 10)

    def test_invalid_state_is_rejected(self):
        response = self.client.put("/api/state", json={"state": {"g": [], "i": {}}})
        self.assertEqual(response.status_code, 400)

    def test_pwa_routes_serve_cached_app_shell_assets(self):
        self.assertEqual(self.client.get("/").status_code, 302)
        for route in (
            "/Frontend/HTML/index.html",
            "/Frontend/CSS/styles.css",
            "/Frontend/JS/app.js",
            "/Frontend/JS/seed.json",
        ):
            response = self.client.get(route)
            self.assertEqual(response.status_code, 200)
            response.close()

        worker = self.client.get("/sw.js")
        self.assertEqual(worker.status_code, 200)
        self.assertEqual(worker.headers["Service-Worker-Allowed"], "/")
        worker.close()


if __name__ == "__main__":
    unittest.main()
