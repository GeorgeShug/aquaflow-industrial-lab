BEGIN;

CREATE TABLE IF NOT EXISTS telemetry_samples (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    simulation_id UUID NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tempo_s INTEGER NOT NULL CHECK (tempo_s >= 0),
    nivel_pct NUMERIC(5,2) NOT NULL CHECK (nivel_pct BETWEEN 0 AND 100),
    volume_l NUMERIC(10,2) NOT NULL CHECK (volume_l >= 0),
    capacidade_l NUMERIC(10,2) NOT NULL CHECK (capacidade_l > 0),
    vazao_entrada_l_min NUMERIC(10,2) NOT NULL CHECK (vazao_entrada_l_min >= 0),
    vazao_saida_l_min NUMERIC(10,2) NOT NULL CHECK (vazao_saida_l_min >= 0),
    bomba_ligada BOOLEAN NOT NULL,
    bloqueio BOOLEAN NOT NULL,
    modo TEXT NOT NULL,
    simulacao BOOLEAN NOT NULL DEFAULT TRUE CHECK (simulacao),
    CHECK (volume_l <= capacidade_l),
    UNIQUE (simulation_id, tempo_s)
);

COMMIT;
