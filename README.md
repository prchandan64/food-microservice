# Campus Dining & Food Microservice

A campus food ordering microservice for student mobility and lifestyle.

## Architecture

- **Backend:** FastAPI (Python 3.11), SQLAlchemy 2.0, Alembic, PostgreSQL 16
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Leaflet
- **Architecture Style:** Layered / Modular Microservice with REST APIs
- **Authentication:** JWT with Role-Based Access Control (Student, Vendor, Admin)

## Repository Structure

```
├── backend/            # FastAPI microservice
│   ├── alembic/        # Database migrations
│   ├── app/            # Source code (api, core, db, models, schemas, services)
│   ├── tests/          # Pytest automated test suite
│   ├── Dockerfile      # Backend container definition
│   └── requirements.txt
├── frontend/           # React TypeScript application
│   ├── src/            # Components, pages, context, and client
│   ├── Dockerfile      # Frontend container definition
│   └── package.json
├── docs/               # Architecture and design specifications
├── contracts/          # Event schema definitions
├── docker-compose.yml  # Multi-container orchestration
└── README.md
```

## Running the Application

### Using Docker Compose

```bash
docker compose up --build -d
```

- Frontend: http://localhost:5173
- Backend API Docs: http://localhost:8001/docs
- Health Check: http://localhost:8001/health/readiness

### Local Development

#### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python -m app.db.seed
uvicorn app.main:app --port 8001 --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Testing

Run backend tests:
```bash
cd backend
pytest -v
```

Run frontend build check:
```bash
cd frontend
npm run build
```
