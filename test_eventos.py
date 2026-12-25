import unittest

from controlador import Controlador
from eventos import EstadoProcesso, capturar_estado, detectar_eventos


class TestEventos(unittest.TestCase):

    def test_sem_mudanca(self):
        anterior = EstadoProcesso(0, 40, False, False)
        atual = EstadoProcesso(10, 39, False, False)

        self.assertEqual(detectar_eventos(anterior, atual), [])

    def test_partida_bomba(self):
        anterior = EstadoProcesso(0, 31, False, False)
        atual = EstadoProcesso(10, 30, True, False)

        eventos = detectar_eventos(anterior, atual)

        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0].codigo, "PUMP_STARTED")
        self.assertEqual(eventos[0].tempo_s, 10)

    def test_parada_bomba(self):
        anterior = EstadoProcesso(0, 79, True, False)
        atual = EstadoProcesso(10, 80, False, False)

        eventos = detectar_eventos(anterior, atual)

        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0].codigo, "PUMP_STOPPED")

    def test_ativacao_intertravamento(self):
        anterior = EstadoProcesso(0, 94, False, False)
        atual = EstadoProcesso(10, 95, False, True)

        eventos = detectar_eventos(anterior, atual)

        self.assertEqual(eventos[0].codigo, "INTERLOCK_ACTIVATED")
        self.assertEqual(eventos[0].tipo, "ALARM")
        self.assertEqual(eventos[0].severidade, "CRITICAL")

    def test_liberacao_intertravamento(self):
        anterior = EstadoProcesso(0, 90, False, True)
        atual = EstadoProcesso(10, 90, False, False)

        eventos = detectar_eventos(anterior, atual)

        self.assertEqual(eventos[0].codigo, "INTERLOCK_CLEARED")

    def test_captura_estado_independente(self):
        c = Controlador()
        anterior = capturar_estado(c)

        c.passo()

        self.assertEqual(anterior.tempo_s, 0)
        self.assertEqual(anterior.nivel_pct, 40.0)

    def test_ciclo_automatico_real(self):
        c = Controlador()
        eventos = []

        for _ in range(42):
            anterior = capturar_estado(c)
            c.passo()
            atual = capturar_estado(c)
            eventos.extend(detectar_eventos(anterior, atual))

        self.assertEqual(
            [e.codigo for e in eventos],
            ["PUMP_STARTED", "PUMP_STOPPED"],
        )
        self.assertEqual(
            [e.tempo_s for e in eventos],
            [120, 420],
        )

    def test_ativacao_alarmes_nivel(self):
        casos = [
            (21, 20, "LOW_LEVEL_ACTIVE", "WARNING"),
            (89, 90, "HIGH_LEVEL_ACTIVE", "WARNING"),
            (94, 95, "CRITICAL_LEVEL_ACTIVE", "CRITICAL"),
        ]

        for antes, depois, codigo, severidade in casos:
            with self.subTest(codigo=codigo):
                anterior = EstadoProcesso(0, antes, False, False)
                atual = EstadoProcesso(10, depois, False, False)

                eventos = detectar_eventos(anterior, atual)

                self.assertEqual(len(eventos), 1)
                self.assertEqual(eventos[0].codigo, codigo)
                self.assertEqual(eventos[0].tipo, "ALARM")
                self.assertEqual(eventos[0].severidade, severidade)

    def test_normalizacao_alarmes_nivel(self):
        casos = [
            (20, 21, "LOW_LEVEL_CLEARED"),
            (90, 89, "HIGH_LEVEL_CLEARED"),
            (95, 94, "CRITICAL_LEVEL_CLEARED"),
        ]

        for antes, depois, codigo in casos:
            with self.subTest(codigo=codigo):
                anterior = EstadoProcesso(0, antes, False, False)
                atual = EstadoProcesso(10, depois, False, False)

                eventos = detectar_eventos(anterior, atual)

                self.assertEqual(len(eventos), 1)
                self.assertEqual(eventos[0].codigo, codigo)
                self.assertEqual(eventos[0].tipo, "EVENT")

    def test_alarme_sem_repeticao(self):
        anterior = EstadoProcesso(0, 96, False, True)
        atual = EstadoProcesso(10, 97, False, True)

        self.assertEqual(detectar_eventos(anterior, atual), [])

    def test_eventos_simultaneos(self):
        anterior = EstadoProcesso(0, 89, True, False)
        atual = EstadoProcesso(10, 96, False, True)

        eventos = detectar_eventos(anterior, atual)

        self.assertEqual(
            [e.codigo for e in eventos],
            [
                "PUMP_STOPPED",
                "INTERLOCK_ACTIVATED",
                "HIGH_LEVEL_ACTIVE",
                "CRITICAL_LEVEL_ACTIVE",
            ],
        )
