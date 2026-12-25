import unittest
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from api import app


class TestTelemetryPersistence(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.simulation_id = uuid4()

        self.payload = {
            "simulation_id": str(self.simulation_id),
            "passos": 12,
        }

    @patch("api.save_sample", return_value=1)
    def test_create_sample(self, save):
        response = self.client.post(
            "/api/telemetry/samples",
            json=self.payload,
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()["created"])
        self.assertEqual(response.json()["id"], 1)
        self.assertEqual(response.json()["telemetry"]["nivel_pct"], 30)
        save.assert_called_once()

    @patch("api.save_sample", return_value=None)
    def test_duplicate_sample(self, save):
        response = self.client.post(
            "/api/telemetry/samples",
            json=self.payload,
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["created"])
        save.assert_called_once()

    @patch("api.save_sample")
    def test_invalid_uuid(self, save):
        self.payload["simulation_id"] = "invalid"

        response = self.client.post(
            "/api/telemetry/samples",
            json=self.payload,
        )

        self.assertEqual(response.status_code, 422)
        save.assert_not_called()

    @patch("api.save_sample")
    def test_invalid_steps(self, save):
        self.payload["passos"] = 721

        response = self.client.post(
            "/api/telemetry/samples",
            json=self.payload,
        )

        self.assertEqual(response.status_code, 422)
        save.assert_not_called()

    @patch("api.save_sample", side_effect=psycopg.OperationalError)
    def test_database_unavailable(self, save):
        response = self.client.post(
            "/api/telemetry/samples",
            json=self.payload,
        )

        self.assertEqual(response.status_code, 503)

    @patch("api.save_sample")
    def test_get_does_not_persist(self, save):
        response = self.client.get("/api/telemetry?passos=12")

        self.assertEqual(response.status_code, 200)
        save.assert_not_called()
