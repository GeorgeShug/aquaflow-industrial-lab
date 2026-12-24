import unittest
from controlador import Controlador


class TestCiclo(unittest.TestCase):

    def test_ciclo_automatico(self):
        c = Controlador()
        eventos = []

        for _ in range(120):
            anterior = c.bomba_ligada
            c.passo()

            if anterior != c.bomba_ligada:
                eventos.append(c.tempo)

            self.assertGreaterEqual(c.nivel, 0)
            self.assertLessEqual(c.nivel, 100)
            self.assertFalse(c.bloqueio)

        self.assertEqual(eventos, [120, 420, 1020])
        self.assertEqual(c.tempo, 1200)
        self.assertAlmostEqual(c.nivel, 60.0)


if __name__ == "__main__":
    unittest.main()
