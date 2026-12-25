# Industrial Alarms and Events

AquaFlow detects process state transitions and stores
industrial events in PostgreSQL.

## Features

- Automatic pump start and stop events.
- Interlock activation and clearance events.
- Low, high and critical level alarms.
- Alarm normalization events.
- Severity classification.
- Duplicate prevention.
- Session-based historical retrieval.
- Dashboard integration with persistent event history.

## Simulated Alarm Thresholds

- Low level: 20%.
- High level: 90%.
- Critical level: 95%.

These thresholds are educational design parameters,
not certified industrial safety limits.

## Database Migration

After configuring the main database and applying
migration 001, run:

    sudo docker compose exec -T db psql -U aquaflow -d aquaflow -v ON_ERROR_STOP=1 < database/migrations/002_create_industrial_events.sql

## REST API

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | /api/events | Simulated event retrieval |
| POST | /api/events/sync | Persistent event synchronization |
| GET | /api/events/history/{simulation_id} | Stored event history |

## Validation

- 11 event engine tests.
- 10 event API tests.
- 3 PostgreSQL event integration tests.
- Manual dashboard synchronization validation.
- Manual duplicate prevention and session isolation validation.

## Limitations

- Event history is reconstructed from a deterministic simulation.
- Browser history is limited to 60 events.
- Database storage grows across sessions.
- Alarm acknowledgement is not implemented.
- Alarm-specific hysteresis is not implemented.
- Fault injection from the dashboard is not implemented.
- Synchronization is driven by the dashboard, not an independent historian.

Educational simulation only. Not intended for real-world
industrial equipment control.
