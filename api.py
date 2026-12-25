from uuid import UUID

import psycopg
from fastapi import FastAPI, Query, HTTPException, Response
from pydantic import BaseModel, Field
from telemetry_repository import save_sample, list_samples
from event_repository import save_events, get_event_history
from controlador import Controlador
from eventos import Evento, capturar_estado, detectar_eventos
from dataclasses import asdict
from processo import CAPACIDADE, VAZAO_ENTRADA, VAZAO_SAIDA

app = FastAPI(
    title="AquaFlow Industrial Lab",
    description="API educacional de telemetria industrial",
    version="0.4.0",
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


class TelemetryCapture(BaseModel):
    simulation_id: UUID
    passos: int = Field(default=0, ge=0, le=720)


@app.post("/api/telemetry/samples")
def record_telemetry(payload: TelemetryCapture, response: Response):
    sample = telemetry(passos=payload.passos)

    try:
        sample_id = save_sample(payload.simulation_id, sample)
    except (psycopg.Error, KeyError, ValueError):
        raise HTTPException(
            status_code=503,
            detail="Banco de telemetria indisponivel",
        ) from None

    response.status_code = 201 if sample_id is not None else 200

    return {
        "id": sample_id,
        "simulation_id": payload.simulation_id,
        "created": sample_id is not None,
        "telemetry": sample,
    }


@app.get("/api/telemetry/history/{simulation_id}")
def telemetry_history(
    simulation_id: UUID,
    limit: int = Query(default=100, ge=1, le=721),
):
    try:
        samples = list_samples(simulation_id, limit)
    except (psycopg.Error, KeyError, ValueError):
        raise HTTPException(
            status_code=503,
            detail="Banco de telemetria indisponivel",
        ) from None

    return {
        "simulation_id": simulation_id,
        "count": len(samples),
        "samples": samples,
    }


@app.get("/api/events")
def events(passos: int = Query(default=0, ge=0, le=720)):
    c = Controlador()
    historico = []

    for _ in range(passos):
        anterior = capturar_estado(c)
        c.passo()
        atual = capturar_estado(c)

        historico.extend(
            detectar_eventos(anterior, atual)
        )

    return {
        "tempo_s": c.tempo,
        "count": len(historico),
        "events": [asdict(evento) for evento in historico],
        "simulacao": True,
    }


@app.post("/api/events/sync")
def sync_events(payload: TelemetryCapture, response: Response):
    resultado = events(passos=payload.passos)

    registros = [
        Evento(**item)
        for item in resultado["events"]
    ]

    try:
        created = save_events(payload.simulation_id, registros)
    except (psycopg.Error, KeyError, ValueError):
        raise HTTPException(
            status_code=503,
            detail="Banco de eventos indisponivel",
        ) from None

    response.status_code = 201 if created else 200

    return {
        "simulation_id": payload.simulation_id,
        "tempo_s": resultado["tempo_s"],
        "count": len(registros),
        "created_count": created,
    }


@app.get("/api/events/history/{simulation_id}")
def event_history(
    simulation_id: UUID,
    limit: int = Query(default=100, ge=1, le=500),
):
    try:
        registros = get_event_history(simulation_id, limit)
    except (psycopg.Error, KeyError, ValueError):
        raise HTTPException(
            status_code=503,
            detail="Banco de eventos indisponivel",
        ) from None

    return {
        "simulation_id": simulation_id,
        "count": len(registros),
        "events": registros,
    }
