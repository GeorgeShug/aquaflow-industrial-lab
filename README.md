# AquaFlow - Industrial Automation Lab

![CI](https://github.com/GeorgeShug/aquaflow-industrial-lab/actions/workflows/ci.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Next.js](https://img.shields.io/badge/Next.js-16-black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6)
![Simulation](https://img.shields.io/badge/Environment-Simulation-orange)

Educational industrial process simulator and SCADA-inspired
monitoring platform focused on industrial automation
and OT/IT integration.

Developed by George Shug Sakihama.

## Dashboard Preview

![AquaFlow Dashboard](docs/images/dashboard-operation.png)

### Industrial Alarms and Events

![AquaFlow Event History](docs/images/dashboard-events-v040.png)

## Overview

AquaFlow combines industrial process simulation, automatic
control, REST telemetry and a web-based supervisory dashboard.

## Features

- Virtual 100-liter reservoir.
- Flow and level simulation.
- Automatic pump control with hysteresis.
- Critical level alarm and interlock.
- Conditional reset.
- REST telemetry API.
- SCADA-inspired web dashboard.
- Industrial alarm and event history with PostgreSQL persistence.
- Persistent telemetry history and browser session recovery.
- Graceful degradation and recovery during database outages.
- Dynamic process visualization.
- Level trend chart with recent telemetry samples.
- Automated backend tests.
- Automated integration tests with a real PostgreSQL database.
- Continuous Integration with GitHub Actions.
- Full-stack Docker deployment with isolated networking and persistent storage.

## Architecture

    Next.js Supervisory Dashboard
                |
        Next.js API Route
                |
         FastAPI REST API
                |
        Automatic Controller
                |
      Virtual Industrial Process

## Process Parameters

| Parameter | Value |
| --- | --- |
| Reservoir capacity | 100 L |
| Automatic pump start | 30% |
| Automatic pump stop | 80% |
| Critical level interlock | 95% |
| Virtual sampling interval | 10 seconds |
| Validated automatic cycle | 15 minutes |

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Backend | Python, FastAPI |
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Communication | REST API, JSON |
| Testing | unittest, ESLint |
| CI | GitHub Actions |
| Development | Linux, WSL2, Git |

## Getting Started

### Requirements

- Python 3.12
- Node.js 24
- Git

### Clone the repository

    git clone https://github.com/GeorgeShug/aquaflow-industrial-lab.git
    cd aquaflow-industrial-lab

### Start the backend

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m uvicorn api:app --port 8001

API documentation: http://localhost:8001/docs

### Start the frontend

In another terminal, from the repository root:

    cd frontend
    npm ci
    npm run dev

Dashboard: http://localhost:3000

The frontend supports the optional AQUAFLOW_API_URL
environment variable, defaulting to http://127.0.0.1:8001.

## Command-Line Simulations

    python3 simulador.py
    python3 controle.py
    python3 controle_auto.py

## Full Docker Stack

See the [Docker Deployment Guide](docs/docker-deployment.md).

## Database Persistence

See the [Telemetry Persistence Guide](docs/telemetry-persistence.md).

## Industrial Alarms and Events

See the [Industrial Events Guide](docs/industrial-events.md).

## Automated Validation

Backend tests, from the repository root:

    python -m unittest discover -v

Frontend validation:

    cd frontend
    npm run lint
    npm run build

- 48 backend tests and 7 PostgreSQL integration tests passed locally (55 total).
- ESLint validation passed.
- Production build passed.
- GitHub Actions validation passed.

## Roadmap

- [x] Physical process simulation
- [x] Manual pump control
- [x] Automatic pump control
- [x] Alarm and interlock logic
- [x] REST telemetry API
- [x] Supervisory dashboard
- [x] Automated backend tests
- [x] Automated PostgreSQL integration tests
- [x] Continuous Integration
- [ ] Advanced trend charts
- [x] Alarm and event history
- [ ] Alarm acknowledgement and simulated fault scenarios
- [x] PostgreSQL persistence via REST API
- [x] Dashboard integration with persistent history
- [x] Docker Compose full-stack deployment
- [ ] Virtual PLC integration
- [ ] Ladder and Structured Text
- [ ] Modbus TCP
- [ ] MQTT communication

## Sobre o Projeto

O AquaFlow e um laboratorio educacional de Automacao
Industrial e integracao OT/IT.

O projeto integra conhecimentos de instrumentacao,
controle de processos, programacao, supervisao industrial,
testes automatizados e engenharia de software.

## Safety Notice

This project operates exclusively in a simulated
educational environment.

It does not control physical industrial equipment
and must not replace industrial safety systems.

## Author

George Shug Sakihama

Industrial Automation and Software Development.

GitHub: https://github.com/GeorgeShug

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.

## Public Demo Mode

The browser-based demo runs without FastAPI or PostgreSQL.

From the frontend directory, build and start with:

    NEXT_PUBLIC_AQUAFLOW_DEMO=true npm run build
    NEXT_PUBLIC_AQUAFLOW_DEMO=true npm run start -- --port 3002

The demo uses temporary, isolated browser data.
All five backend proxy endpoints are disabled in demo mode.

Local validation confirmed identical telemetry results
between Python and TypeScript for all 721 supported steps.

The full Docker deployment remains the default operating mode.
The public demo does not provide durable database persistence
or simulated fault injection.
