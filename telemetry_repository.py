import os
from uuid import UUID

import psycopg


def get_connection():
    return psycopg.connect(
        host=os.getenv("AQUAFLOW_DB_HOST", "127.0.0.1"),
        port=int(os.getenv("AQUAFLOW_DB_PORT", "5433")),
        dbname=os.getenv("AQUAFLOW_DB_NAME", "aquaflow"),
        user=os.getenv("AQUAFLOW_DB_USER", "aquaflow"),
        password=os.environ["AQUAFLOW_DB_PASSWORD"],
        connect_timeout=5,
    )


def save_sample(simulation_id: UUID, sample: dict):
    params = {
        **sample,
        "simulation_id": simulation_id,
    }

    sql = """
        INSERT INTO telemetry_samples (
            simulation_id,
            tempo_s,
            nivel_pct,
            volume_l,
            capacidade_l,
            vazao_entrada_l_min,
            vazao_saida_l_min,
            bomba_ligada,
            bloqueio,
            modo,
            simulacao
        )
        VALUES (
            %(simulation_id)s,
            %(tempo_s)s,
            %(nivel_pct)s,
            %(volume_l)s,
            %(capacidade_l)s,
            %(vazao_entrada_l_min)s,
            %(vazao_saida_l_min)s,
            %(bomba_ligada)s,
            %(bloqueio)s,
            %(modo)s,
            %(simulacao)s
        )
        ON CONFLICT (simulation_id, tempo_s)
        DO NOTHING
        RETURNING id
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            result = cursor.fetchone()
            return result[0] if result else None


def list_samples(simulation_id: UUID, limit: int = 100):
    from psycopg.rows import dict_row

    sql = """
        SELECT
            id,
            simulation_id,
            recorded_at,
            tempo_s,
            nivel_pct,
            volume_l,
            capacidade_l,
            vazao_entrada_l_min,
            vazao_saida_l_min,
            bomba_ligada,
            bloqueio,
            modo,
            simulacao
        FROM telemetry_samples
        WHERE simulation_id = %s
        ORDER BY tempo_s DESC
        LIMIT %s
    """

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, (simulation_id, limit))
            return list(reversed(cursor.fetchall()))
