from dataclasses import dataclass

from controlador import Controlador


@dataclass(frozen=True)
class EstadoProcesso:
    tempo_s: int
    nivel_pct: float
    bomba_ligada: bool
    bloqueio: bool


@dataclass(frozen=True)
class Evento:
    codigo: str
    tipo: str
    severidade: str
    tempo_s: int
    descricao: str


def capturar_estado(c: Controlador):
    return EstadoProcesso(
        tempo_s=c.tempo,
        nivel_pct=c.nivel,
        bomba_ligada=c.bomba_ligada,
        bloqueio=c.bloqueio,
    )


def detectar_eventos(anterior, atual):
    eventos = []

    if anterior.bomba_ligada != atual.bomba_ligada:
        eventos.append(Evento(
            codigo="PUMP_STARTED" if atual.bomba_ligada else "PUMP_STOPPED",
            tipo="EVENT",
            severidade="INFO",
            tempo_s=atual.tempo_s,
            descricao="Bomba ligada" if atual.bomba_ligada else "Bomba desligada",
        ))

    if anterior.bloqueio != atual.bloqueio:
        eventos.append(Evento(
            codigo="INTERLOCK_ACTIVATED" if atual.bloqueio else "INTERLOCK_CLEARED",
            tipo="ALARM" if atual.bloqueio else "EVENT",
            severidade="CRITICAL" if atual.bloqueio else "INFO",
            tempo_s=atual.tempo_s,
            descricao="Intertravamento ativado" if atual.bloqueio else "Intertravamento liberado",
        ))

    eventos.extend(detectar_alarmes_nivel(anterior, atual))
    return eventos


NIVEL_ALARME_BAIXO = 20.0
NIVEL_ALARME_ALTO = 90.0
NIVEL_ALARME_CRITICO = 95.0


def detectar_alarmes_nivel(anterior, atual):
    alarmes = []

    regras = [
        (
            "LOW_LEVEL",
            anterior.nivel_pct <= NIVEL_ALARME_BAIXO,
            atual.nivel_pct <= NIVEL_ALARME_BAIXO,
            "WARNING",
            "Nivel baixo",
        ),
        (
            "HIGH_LEVEL",
            anterior.nivel_pct >= NIVEL_ALARME_ALTO,
            atual.nivel_pct >= NIVEL_ALARME_ALTO,
            "WARNING",
            "Nivel alto",
        ),
        (
            "CRITICAL_LEVEL",
            anterior.nivel_pct >= NIVEL_ALARME_CRITICO,
            atual.nivel_pct >= NIVEL_ALARME_CRITICO,
            "CRITICAL",
            "Nivel critico",
        ),
    ]

    for codigo, estava_ativo, esta_ativo, severidade, descricao in regras:
        if estava_ativo == esta_ativo:
            continue

        alarmes.append(Evento(
            codigo=f"{codigo}_ACTIVE" if esta_ativo else f"{codigo}_CLEARED",
            tipo="ALARM" if esta_ativo else "EVENT",
            severidade=severidade if esta_ativo else "INFO",
            tempo_s=atual.tempo_s,
            descricao=descricao if esta_ativo else f"{descricao} normalizado",
        ))

    return alarmes
