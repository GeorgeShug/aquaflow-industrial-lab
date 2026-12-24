
import unittest
from controlador import Controlador


class TestControlador(unittest.TestCase):

    def test_partida_nivel_baixo(self):
        c = Controlador(nivel=30)
        c.avaliar()
        self.assertTrue(c.bomba_ligada)

    def test_parada_nivel_alto(self):
        c = Controlador(nivel=80, bomba_ligada=True)
        c.avaliar()
        self.assertFalse(c.bomba_ligada)

    def test_histerese_ligada(self):
        c = Controlador(nivel=50, bomba_ligada=True)
        c.avaliar()
        self.assertTrue(c.bomba_ligada)

    def test_histerese_desligada(self):
        c = Controlador(nivel=50)
        c.avaliar()
        self.assertFalse(c.bomba_ligada)

    def test_alarme_critico(self):
        c = Controlador(nivel=95, bomba_ligada=True)
        c.avaliar()
        self.assertTrue(c.bloqueio)
        self.assertFalse(c.bomba_ligada)

    def test_bloqueio_impede_partida(self):
        c = Controlador(nivel=20, bloqueio=True)
        c.avaliar()
        self.assertFalse(c.bomba_ligada)

    def test_reset_negado(self):
        c = Controlador(nivel=95, bloqueio=True)
        self.assertFalse(c.reset())
        self.assertTrue(c.bloqueio)

    def test_reset_permitido(self):
        c = Controlador(nivel=70, bloqueio=True)
        self.assertTrue(c.reset())
        self.assertFalse(c.bloqueio)


if __name__ == "__main__":
    unittest.main()
