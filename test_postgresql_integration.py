import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient

from api import app
from telemetry_repository import get_connection


@unittest.skipUnless(
    os.getenv("AQUAFLOW_RUN_DB_TESTS") == "1",
    "Database integration tests disabled",
)
class TestPostgreSQLIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if (
            os.getenv("AQUAFLOW_DB_NAME") != "aquaflow_test"
            or os.getenv("AQUAFLOW_DB_USER") != "aquaflow_test"
        ):
            raise RuntimeError("Dedicated test database required")

        with get_connection() as conn:
            row = conn.execute(
                "SELECT current_database(), current_user"
            ).fetchone()

        if row != ("aquaflow_test", "aquaflow_test"):
            raise RuntimeError("Unexpected database connection")

    def setUp(self):
        self.client = self.enterContext(TestClient(app))
        self.session = str(uuid4())

    def save(self, passos, session=None):
        return self.client.post(
            "/api/telemetry/samples",
            json={
                "simulation_id": session or self.session,
                "passos": passos,
            },
        )

    def history(self, session=None, limit=60):
        return self.client.get(
            f"/api/telemetry/history/{session or self.session}",
            params={"limit": limit},
        )

    def test_real_insert(self):
        response = self.save(0)
        self.assertEqual(response.status_code, 201)

        result = self.history()
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["count"], 1)
        self.assertEqual(result.json()["samples"][0]["tempo_s"], 0)

    def test_duplicate_prevention(self):
        self.assertEqual(self.save(12).status_code, 201)
        self.assertEqual(self.save(12).status_code, 200)
        self.assertEqual(self.history().json()["count"], 1)

    def test_history_order_and_limit(self):
        for step in (42, 0, 12):
            self.assertEqual(self.save(step).status_code, 201)

        response = self.history(limit=2)
        self.assertEqual(response.status_code, 200)

        times = [
            sample["tempo_s"]
            for sample in response.json()["samples"]
        ]

        self.assertEqual(times, [120, 420])

    def test_session_isolation(self):
        other = str(uuid4())

        self.assertEqual(self.save(0).status_code, 201)
        self.assertEqual(self.save(12, other).status_code, 201)

        first = self.history().json()
        second = self.history(other).json()

        self.assertEqual(first["count"], 1)
        self.assertEqual(second["count"], 1)
        self.assertEqual(first["samples"][0]["tempo_s"], 0)
        self.assertEqual(second["samples"][0]["tempo_s"], 120)

    def test_event_sync_idempotence(self):
        payload = {
            "simulation_id": self.session,
            "passos": 42,
        }

        first = self.client.post("/api/events/sync", json=payload)
        second = self.client.post("/api/events/sync", json=payload)

        self.assertEqual(first.status_code, 201)
        self.assertEqual(first.json()["created_count"], 2)

        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.json()["created_count"], 0)

        history = self.client.get(
            f"/api/events/history/{self.session}"
        )

        self.assertEqual(history.status_code, 200)
        self.assertEqual(history.json()["count"], 2)

    def test_event_history_limit_and_isolation(self):
        other = str(uuid4())

        response = self.client.post(
            "/api/events/sync",
            json={"simulation_id": self.session, "passos": 42},
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.post(
            "/api/events/sync",
            json={"simulation_id": other, "passos": 12},
        )
        self.assertEqual(response.status_code, 201)

        history = self.client.get(
            f"/api/events/history/{self.session}",
            params={"limit": 1},
        )

        self.assertEqual(history.json()["count"], 1)
        self.assertEqual(
            history.json()["events"][0]["codigo"],
            "PUMP_STOPPED",
        )

        history_other = self.client.get(
            f"/api/events/history/{other}"
        )

        self.assertEqual(history_other.json()["count"], 1)
        self.assertEqual(
            history_other.json()["events"][0]["codigo"],
            "PUMP_STARTED",
        )

    def test_event_incremental_sync(self):
        for step in (12, 42):
            response = self.client.post(
                "/api/events/sync",
                json={
                    "simulation_id": self.session,
                    "passos": step,
                },
            )
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.json()["created_count"], 1)

        history = self.client.get(
            f"/api/events/history/{self.session}"
        )

        self.assertEqual(
            [e["tempo_s"] for e in history.json()["events"]],
            [120, 420],
        )
