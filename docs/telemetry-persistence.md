# Telemetry Persistence

AquaFlow uses PostgreSQL 16 and Psycopg 3 to store
simulated industrial telemetry.

## Database Infrastructure

- PostgreSQL 16 Alpine.
- Docker Compose.
- Dedicated persistent volume.
- Local port 5433.
- Credentials excluded from version control.

## Local Setup

From the repository root, generate a local password
if the .env file does not already exist:

    if [ ! -e .env ]; then
      (umask 077; printf 'AQUAFLOW_DB_PASSWORD=%s\n' "$(python3 -c 'import secrets; print(secrets.token_hex(24))')" > .env)
    fi

Start the database:

    sudo docker compose up -d db

Check its health:

    sudo docker compose ps

Apply the database migrations:

    sudo docker compose exec -T db psql -U aquaflow -d aquaflow -v ON_ERROR_STOP=1 < database/migrations/001_create_telemetry_samples.sql

Install Python dependencies and load local credentials:

    source .venv/bin/activate
    python -m pip install -r requirements.txt
    set -a
    source .env
    set +a

Start the API:

    python -m uvicorn api:app --port 8001

## REST Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /api/telemetry | Calculate simulated telemetry |
| POST | /api/telemetry/samples | Persist a telemetry sample |
| GET | /api/telemetry/history/{simulation_id} | Retrieve stored samples |

The POST endpoint accepts a simulation UUID and
the number of simulation steps.

## Data Integrity

- Primary key generated automatically.
- Required fields.
- Range constraints.
- Session UUID.
- Unique session and virtual timestamp.
- Duplicate insertion prevention.
- Parameterized SQL.
- Transaction management.

## Validation

- 27 passing automated backend tests.
- Local PostgreSQL connection validated.
- Real database insertion validated.
- Duplicate insertion prevention validated.
- Historical query and result limit validated.

API tests use mocks. Real PostgreSQL integration
has also been validated locally.

## Limitations

Dashboard persistence integration is implemented.
The current persistence API is intended exclusively
for a local educational simulation.

A production deployment would require restricted
database roles, authentication and additional
security controls.

Do not remove the database volume if you wish to
preserve your stored telemetry.

## Dashboard Integration

- Automatic telemetry storage through the REST API.
- Unique simulation sessions identified by UUID.
- Browser session recovery using localStorage.
- Historical chart limited to the latest 60 samples.
- Independent telemetry and persistence status indicators.
- Database outage recovery without restarting the application.

## Manual Integration Validation

- [x] Telemetry storage during simulation.
- [x] Historical recovery after browser reload.
- [x] Isolation between simulation sessions.
- [x] Graceful degradation during database outages.
- [x] Persistence recovery after database restart.

## Current Limitations

- Samples missed during database outages are not automatically retried.
- Database storage grows across simulation sessions.
- Automatic data retention policies are not implemented.

## Automated PostgreSQL Integration Tests

A dedicated Docker Compose configuration provides an
isolated PostgreSQL test database on port 5434.

The test environment uses temporary storage and does not
share the main database volume.

Automated integration coverage includes:

- Real telemetry insertion and retrieval.
- Duplicate prevention.
- Historical ordering and result limits.
- Simulation session isolation.

The integration suite is enabled explicitly through
AQUAFLOW_RUN_DB_TESTS=1 and requires the dedicated
aquaflow_test database.

GitHub Actions includes a separate PostgreSQL integration
job that starts the database, applies the SQL migrations,
runs the tests and removes the test environment.

### Running Integration Tests Locally

Activate the Python virtual environment and start
the dedicated test database:

    sudo docker compose -p aquaflow-test -f compose.test.yml up -d --wait

Apply the database migrations:

    sudo docker compose -p aquaflow-test -f compose.test.yml exec -T db-test psql -U aquaflow_test -d aquaflow_test -v ON_ERROR_STOP=1 < database/migrations/001_create_telemetry_samples.sql
    sudo docker compose -p aquaflow-test -f compose.test.yml exec -T db-test psql -U aquaflow_test -d aquaflow_test -v ON_ERROR_STOP=1 < database/migrations/002_create_industrial_events.sql

Run the integration tests:

    AQUAFLOW_RUN_DB_TESTS=1 \
    AQUAFLOW_DB_HOST=127.0.0.1 \
    AQUAFLOW_DB_PORT=5434 \
    AQUAFLOW_DB_NAME=aquaflow_test \
    AQUAFLOW_DB_USER=aquaflow_test \
    AQUAFLOW_DB_PASSWORD=aquaflow_test_local \
    python -m unittest test_postgresql_integration -v

Remove the temporary test environment:

    sudo docker compose -p aquaflow-test -f compose.test.yml down

The default test command skips database integration
tests unless explicitly enabled.
