# Campus Food Microservice — Student Mobility & Lifestyle Platform

Independent, production-grade microservice for campus student dining, restaurant discovery, transaction-safe cart and checkout, vendor restaurant administration, explainable recommendations, secure pickup verification, and bus-stop pickup planning.

## Architecture Highlights

- **Framework**: FastAPI (Python 3.11+)
- **ORM**: SQLAlchemy 2.0 with PostgreSQL 16
- **Migrations**: Alembic with 13 normalized relational tables
- **Validation**: Pydantic v2
- **Authentication**: Shared HS256 JWT compatibility with Transportation & Central Platform
- **Security**: Server-side total recalculation, atomic holds, constant-time HMAC pickup code verification
- **Failure Isolation**: Graceful degradation if Transportation service is offline

## Directory Structure

```text
services/food/
├── app/
│   ├── api/v1/endpoints/    # REST API endpoints
│   ├── core/                # Settings, Security, JWT auth
│   ├── db/                  # Database session, seed data
│   ├── integrations/        # Transportation REST client
│   ├── models/              # 13 SQLAlchemy database models
│   ├── schemas/             # Pydantic v2 schemas
│   ├── services/            # Business logic and transactions
│   └── main.py              # Application entrypoint & lifespan
├── alembic/                 # Alembic migration scripts
├── tests/                   # Pytest test suite
├── Dockerfile
├── requirements.txt
└── README.md
```

## Running Locally

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

2. Start the Food FastAPI backend:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
   ```

3. Open Swagger UI Documentation:
   `http://localhost:8001/docs`
