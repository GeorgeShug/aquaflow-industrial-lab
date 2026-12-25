from dataclasses import asdict
from uuid import UUID

from psycopg.rows import dict_row

from eventos import Evento
from telemetry_repository import get_connection


def save_events(simulation_id: UUID, eventos: list[Evento]):
    sql = """
        INSERT INTO industrial_events (
            simulation_id,
            tempo_s,
            codigo,
            tipo,
            severidade,
            descricao
        )
        VALUES (
            %(simulation_id)s,
            %(tempo_s)s,
            %(codigo)s,
            %(tipo)s,
            %(severidade)s,
            %(descricao)s
        )
        ON CONFLICT (simulation_id, tempo_s, codigo)
        DO NOTHING
    """

    created = 0

    with get_connection() as connection:
        with connection.cursor() as cursor:
            for evento in eventos:
                params = {
                    **asdict(evento),
                    "simulation_id": simulation_id,
                }

                cursor.execute(sql, params)
                created += cursor.rowcount

    return created


def get_event_history(simulation_id: UUID, limit: int = 100):
    sql = """
        SELECT
            id,
            simulation_id,
            recorded_at,
            tempo_s,
            codigo,
            tipo,
            severidade,
            descricao
        FROM industrial_events
        WHERE simulation_id = %s
        ORDER BY tempo_s DESC, id DESC
        LIMIT %s
    """

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, (simulation_id, limit))
            return list(reversed(cursor.fetchall()))
