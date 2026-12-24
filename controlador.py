from dataclasses import dataclass
from processo import (
    CAPACIDADE,
    INTERVALO,
    atualizar_volume,
    calcular_nivel,
)

NIVEL_MINIMO = 30
NIVEL_MAXIMO = 80
NIVEL_CRITICO = 95
TOLERANCIA = 1e-9


@dataclass
class Controlador:
    nivel: float = 40.0
    bomba_ligada: bool = False
    bloqueio: bool = False
    tempo: int = 0

    @property
    def volume(self):
        return self.nivel / 100 * CAPACIDADE

    def avaliar(self):
        if self.nivel >= NIVEL_CRITICO - TOLERANCIA:
            self.bloqueio = True

        if self.bloqueio:
            self.bomba_ligada = False

        elif self.nivel <= NIVEL_MINIMO + TOLERANCIA:
            self.bomba_ligada = True

        elif self.nivel >= NIVEL_MAXIMO - TOLERANCIA:
            self.bomba_ligada = False

    def passo(self):
        self.avaliar()

        novo_volume = atualizar_volume(
            self.volume, self.bomba_ligada
        )

        self.nivel = calcular_nivel(novo_volume)
        self.tempo += INTERVALO

        self.avaliar()

    def reset(self):
        if self.nivel < NIVEL_CRITICO - TOLERANCIA:
            self.bloqueio = False
            return True

        return False
