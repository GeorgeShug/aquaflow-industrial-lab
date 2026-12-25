import unittest
from unittest.mock import patch
import psycopg

from fastapi.testclient import TestClient
from api import app


class TestAPIEventos(unittest.TestCase):

    def setUp(self):
        self.client = self.enterContext(TestClient(app))

    def test_estado_inicial(self):
        response = self.client.get("/api/events?passos=0")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 0)
        self.assertEqual(response.json()["events"], [])

    def test_partida_automatica(self):
        response = self.client.get("/api/events?passos=12")
        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["count"], 1)
        self.assertEqual(data["events"][0]["codigo"], "PUMP_STARTED")
        self.assertEqual(data["events"][0]["tempo_s"], 120)

    def test_ciclo_completo(self):
        response = self.client.get("/api/events?passos=42")
        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["count"], 2)
        self.assertEqual(
            [e["codigo"] for e in data["events"]],
            ["PUMP_STARTED", "PUMP_STOPPED"],
        )

    def test_parametros_invalidos(self):
        for value in (-1, 721, "abc"):
            with self.subTest(value=value):
                response = self.client.get(
                    "/api/events",
                    params={"passos": value},
                )
                self.assertEqual(response.status_code, 422)

    def test_consultas_independentes(self):
        first = self.client.get("/api/events?passos=42")
        second = self.client.get("/api/events?passos=0")

        self.assertEqual(first.json()["count"], 2)
        self.assertEqual(second.json()["count"], 0)

    def test_sync_database_unavailable(self):
        with patch(
            "api.save_events",
            side_effect=psycopg.OperationalError("Database offline"),
        ):
            response = self.client.post(
                "/api/events/sync",
                json={
                    "simulation_id": "00000000-0000-4000-8000-000000000001",
                    "passos": 42,
                },
            )
        self.assertEqual(response.status_code, 503)

    def test_history_database_unavailable(self):
        with patch(
            "api.get_event_history",
            side_effect=psycopg.OperationalError("Database offline"),
        ):
            response = self.client.get(
                "/api/events/history/00000000-0000-4000-8000-000000000001"
            )
        self.assertEqual(response.status_code, 503)

    def test_sync_invalid_payload(self):
        response = self.client.post(
            "/api/events/sync",
            json={"simulation_id": "invalid", "passos": 42},
        )
        self.assertEqual(response.status_code, 422)

    def test_history_invalid_parameters(self):
        response = self.client.get("/api/events/history/invalid")
        self.assertEqual(response.status_code, 422)

        response = self.client.get(
            "/api/events/history/00000000-0000-4000-8000-000000000001",
            params={"limit": 0},
        )
        self.assertEqual(response.status_code, 422)

    def test_get_events_does_not_persist(self):
        with patch("api.save_events") as save:
            response = self.client.get("/api/events?passos=42")
            self.assertEqual(response.status_code, 200)
            save.assert_not_called()
