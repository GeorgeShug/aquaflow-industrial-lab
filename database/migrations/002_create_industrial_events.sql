BEGIN;

CREATE TABLE industrial_events (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    simulation_id UUID NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tempo_s INTEGER NOT NULL CHECK (tempo_s >= 0),
    codigo TEXT NOT NULL CHECK (codigo <> ''),
    tipo TEXT NOT NULL CHECK (tipo IN ('EVENT', 'ALARM')),
    severidade TEXT NOT NULL CHECK (
        severidade IN ('INFO', 'WARNING', 'CRITICAL')
    ),
    descricao TEXT NOT NULL,
    CHECK (
        (tipo = 'EVENT' AND severidade = 'INFO')
        OR
        (tipo = 'ALARM' AND severidade IN ('WARNING', 'CRITICAL'))
    ),
    UNIQUE (simulation_id, tempo_s, codigo)
);

COMMIT;
