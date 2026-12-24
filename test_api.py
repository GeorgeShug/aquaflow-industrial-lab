import unittest
from fastapi.testclient import TestClient
from api import app


class TestAPI(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_health(self):
        r = self.client.get("/api/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")

    def test_telemetria_inicial(self):
        r = self.client.get("/api/telemetry")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["nivel_pct"], 40)
        self.assertFalse(r.json()["bomba_ligada"])

    def test_partida_automatica(self):
        r = self.client.get("/api/telemetry?passos=12")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["nivel_pct"], 30)
        self.assertTrue(r.json()["bomba_ligada"])

    def test_parada_automatica(self):
        r = self.client.get("/api/telemetry?passos=42")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["nivel_pct"], 80)
        self.assertFalse(r.json()["bomba_ligada"])

    def test_parametros_invalidos(self):
        for valor in ["-1", "721", "abc"]:
            with self.subTest(valor=valor):
                r = self.client.get(
                    "/api/telemetry", params={"passos": valor}
                )
                self.assertEqual(r.status_code, 422)

    def test_consultas_independentes(self):
        self.client.get("/api/telemetry?passos=42")
        r = self.client.get("/api/telemetry")
        self.assertEqual(r.json()["nivel_pct"], 40)

    def test_limite_de_ciclos(self):
        r = self.client.get("/api/telemetry?passos=720")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["tempo_s"], 7200)


if __name__ == "__main__":
    unittest.main()
