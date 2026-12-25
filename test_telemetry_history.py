import unittest
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from api import app


class TestTelemetryHistory(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.session = uuid4()
        self.url = f"/api/telemetry/history/{self.session}"

    @patch("api.list_samples")
    def test_history(self, repository):
        repository.return_value = [
            {"tempo_s": 0, "nivel_pct": 40},
            {"tempo_s": 120, "nivel_pct": 30},
        ]

        response = self.client.get(self.url + "?limit=10")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 2)
        self.assertEqual(response.json()["samples"][1]["nivel_pct"], 30)
        repository.assert_called_once_with(self.session, 10)

    @patch("api.list_samples", return_value=[])
    def test_empty_history(self, repository):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)
        self.assertEqual(response.json()["samples"], [])

    @patch("api.list_samples")
    def test_invalid_limit(self, repository):
        response = self.client.get(self.url + "?limit=722")

        self.assertEqual(response.status_code, 422)
        repository.assert_not_called()

    @patch("api.list_samples")
    def test_invalid_uuid(self, repository):
        response = self.client.get(
            "/api/telemetry/history/invalid"
        )

        self.assertEqual(response.status_code, 422)
        repository.assert_not_called()

    @patch("api.list_samples", side_effect=psycopg.OperationalError)
    def test_database_unavailable(self, repository):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 503)
