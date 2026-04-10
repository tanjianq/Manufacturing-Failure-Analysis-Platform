# Manufacturing Failure Analysis Platform

Manufacturing Failure Analysis Platform is a backend-focused system for ingesting manufacturing diagnostic XML logs, transforming them into structured relational data, and exposing APIs for event investigation and failure analytics.

This project is built as a portfolio-grade backend service that reflects realistic engineering workflows: log ingestion, ETL-style parsing, normalized data modeling, analytics endpoints, and containerized local development.

## Why this project exists

In many manufacturing environments, diagnostic information is scattered across raw XML logs and manual notes. That slows down failure triage and root-cause analysis.

This platform centralizes those workflows so engineers can:

- trace a unit’s full event timeline by serial number
- search failures by station, operation, and error code
- identify repeated failures and top error trends
- generate station/operation-level summaries for faster debugging

## Portfolio positioning

This project demonstrates practical backend/software data-engineering skills:

- Python backend API design with FastAPI
- data ingestion and XML parsing
- relational schema design with SQLAlchemy
- analytics-oriented query patterns
- testable architecture with pytest
- Dockerized local development workflow

## MVP features

- Upload diagnostic log files (`.xml`)
- Parse XML logs into structured event records
- Persist uploads, units, stations, and events in a relational DB
- Query/search events via REST APIs
- Unit timeline endpoint by serial number
- Analytics endpoints:
  - top error codes
  - failure rate by station
  - operation summary
  - repeat failures
- Health check endpoint
- Auto-generated Swagger/OpenAPI docs

## Technology stack

- **FastAPI** (web framework)
- **SQLAlchemy 2.x** (ORM)
- **SQLite** for local MVP (switchable to PostgreSQL via `DATABASE_URL`)
- **Pydantic v2** (request/response models)
- **pytest** (tests)
- **Docker / docker-compose** (containerized dev)

## High-level architecture

```text
XML Upload -> Parser Service -> Ingestion Service -> PostgreSQL/SQLite
                                            |
                                            +-> FastAPI routes (Events / Analytics / Uploads)
```

- `parser_service` normalizes XML events
- `ingestion_service` manages upsert-style unit/station handling and event inserts
- `analytics_service` provides aggregate query logic
- API route modules stay thin and delegate business logic to services

## Project structure

```text
app/
  api/
    routes_auth.py
    routes_uploads.py
    routes_events.py
    routes_analytics.py
  core/
    config.py
  db/
    base.py
    session.py
  models/
    upload.py
    unit.py
    station.py
    event.py
  schemas/
    upload.py
    event.py
    analytics.py
  services/
    parser_service.py
    ingestion_service.py
    analytics_service.py
  main.py

tests/
  test_app.py

Dockerfile
docker-compose.yml
.env.example
requirements.txt
README.md
```

## API roadmap

### Auth (scaffolded placeholders)

- `POST /auth/register`
- `POST /auth/login`

### Uploads

- `POST /uploads`
- `GET /uploads`
- `GET /uploads/{upload_id}`

### Events

- `GET /events`
  - supports filters like `serial_number`, `error_code`, `station`, `start_time`, `end_time`
- `GET /events/{event_id}`
- `GET /units/{serial_number}/timeline`

### Analytics

- `GET /analytics/top-errors`
- `GET /analytics/failure-rate-by-station`
- `GET /analytics/operation-summary`
- `GET /analytics/repeat-failures`

## Local development

1. Clone repository
2. Create virtual environment
3. Install dependencies
4. Copy environment template
5. Run app

```bash
git clone https://github.com/tanjianq/Manufacturing-Failure-Analysis-Platform.git
cd Manufacturing-Failure-Analysis-Platform
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open:

- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Run with Docker

```bash
cp .env.example .env
docker-compose up --build
```

Open Swagger at `http://127.0.0.1:8000/docs`.

## Future extensions

The current architecture is intentionally designed for easy extension:

- JWT authentication and user/role model
- background workers for asynchronous ingestion
- rule engine / recommendation engine for failure suggestions
- dashboard/BI integration (e.g., Superset/Grafana)
- PostgreSQL-first deployment profile

## License

This project is licensed under the terms in `LICENSE`.
