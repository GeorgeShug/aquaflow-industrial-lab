from dataclasses import dataclass

NIVEL_MINIMO = 30
NIVEL_MAXIMO = 80
NIVEL_CRITICO = 95


@dataclass
class Controlador:
    nivel: float = 40.0
    bomba_ligada: bool = False
    bloqueio: bool = False

    def avaliar(self):
        if self.nivel >= NIVEL_CRITICO:
            self.bloqueio = True

        if self.bloqueio:
            self.bomba_ligada = False

        elif self.nivel <= NIVEL_MINIMO:
            self.bomba_ligada = True

        elif self.nivel >= NIVEL_MAXIMO:
            self.bomba_ligada = False

    def passo(self):
        self.avaliar()

        entrada = 15 if self.bomba_ligada else 0
        saida = 5

        self.nivel = max(
            0, min(100, self.nivel + entrada - saida)
        )

        self.avaliar()

    def reset(self):
        if self.nivel < NIVEL_CRITICO:
            self.bloqueio = False
            return True

        return False
