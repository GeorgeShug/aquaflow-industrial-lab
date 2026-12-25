# Full Docker Stack

AquaFlow can run as a complete Docker Compose application,
without separate Python, Node.js or PostgreSQL installations.

## Requirements

- Docker Engine.
- Docker Compose.
- Local environment configuration.

## Configuration

For a fresh clone, copy .env.example to .env and configure
a strong AQUAFLOW_DB_PASSWORD.

Never commit the .env file or reuse production credentials.

## Start the Application

    docker compose -p aquaflow-full -f compose.full.yml up --build -d --wait

On Linux systems requiring elevated Docker permissions,
prefix the commands with sudo.

Open the dashboard at:

    http://localhost:3001

## Architecture

- Frontend: Next.js, internal port 3000.
- Backend: FastAPI, internal port 8001.
- Database: PostgreSQL, internal port 5432.
- Only the frontend is published on localhost port 3001.
- Backend and database use the internal Docker network.
- Application containers run as non-root users.

## Database Initialization

SQL migrations are applied automatically when a new
database volume is initialized.

Existing volumes require explicit application of new
migrations when the database schema changes.

## Check Service Status

    docker compose -p aquaflow-full -f compose.full.yml ps

All three containers include health checks.

## Stop the Application

    docker compose -p aquaflow-full -f compose.full.yml down

The named database volume is preserved.

Do not add the -v option if stored data must be retained.

## Manual Validation

- Backend Docker image built successfully.
- Frontend Docker image built successfully.
- Automatic database initialization verified.
- Container networking verified.
- Dashboard telemetry and event persistence verified.
- Data preserved after container recreation.
- Three service health checks verified.

## Current Limitations

- Local deployment only.
- No public authentication or request rate limiting.
- No automated full-stack container smoke test in CI.
- Frontend image size can be optimized further.
- Additional security controls are required for public hosting.

Educational industrial simulation only.
