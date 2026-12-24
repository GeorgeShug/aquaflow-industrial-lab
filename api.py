from fastapi import FastAPI, Query
from controlador import Controlador
from processo import CAPACIDADE, VAZAO_ENTRADA, VAZAO_SAIDA

app = FastAPI(
    title="AquaFlow Industrial Lab",
    description="API educacional de telemetria industrial",
    version="0.3.0",
)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "AquaFlow API",
        "environment": "simulation",
    }


@app.get("/api/telemetry")
def telemetry(passos: int = Query(default=0, ge=0, le=720)):
    c = Controlador()

    for _ in range(passos):
        c.passo()

    return {
        "tempo_s": c.tempo,
        "nivel_pct": round(c.nivel, 2),
        "volume_l": round(c.volume, 2),
        "capacidade_l": CAPACIDADE,
        "vazao_entrada_l_min": (
            VAZAO_ENTRADA if c.bomba_ligada else 0.0
        ),
        "vazao_saida_l_min": VAZAO_SAIDA,
        "bomba_ligada": c.bomba_ligada,
        "bloqueio": c.bloqueio,
        "modo": "automatico",
        "simulacao": True,
    }
