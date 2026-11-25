import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import settings
from app.db.session import engine, Base, get_db
import app.models  # load all 13 database models
from app.api.v1.router import api_v1_router
from app.db.seed import seed_food_database_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Apply authoritative Alembic migrations or create tables
    try:
        from alembic.config import Config
        from alembic import command
        ini_path = os.path.join(os.path.dirname(__file__), "..", "alembic.ini")
        if os.path.exists(ini_path):
            alembic_cfg = Config(ini_path)
            command.upgrade(alembic_cfg, "head")
        else:
            Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"[FOOD_MIGRATION_NOTICE] Controlled schema initialization: {e}")
        try:
            Base.metadata.create_all(bind=engine)
        except Exception as fb_err:
            print(f"[FOOD_MIGRATION_WARNING] Fallback schema creation: {fb_err}")

    # Seed development data safely if empty
    try:
        db = Session(bind=engine)
        seed_food_database_if_empty(db)
        db.close()
    except Exception as e:
        print(f"[FOOD_SEED_WARNING] Seed check encountered: {e}")

    yield
    # Shutdown logic
    pass


app = FastAPI(
    title="Student Mobility & Lifestyle Platform — Food Microservice",
    description="""
## Autonomous University System Architecture Design (SAD) Final Project
Independent, production-grade microservice for campus student dining, restaurant discovery,
transaction-safe cart & checkout, vendor restaurant administration, explainable recommendations,
secure pickup verification, and transit-stop pickup planning.

### Key Architectural Capabilities:
- **13 Normalized Relational Tables** (UUID primary keys, full relational integrity)
- **Transaction-Safe Order Checkout** (Atomic hold, Decimal currency calculations, Stock consistency)
- **Zero-Double-Billing Idempotency** (Enforces unique idempotency keys)
- **Secure 6-Digit Counter Pickup Verification** (HMAC-SHA256 constant-time verification)
- **Explainable Multi-Criteria Academic Recommendation Engine** (MCA-SE)
- **Decoupled Transit Integration Boundary** (Graceful degradation on Transportation downtime)
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health & Diagnostics
@app.get("/health", tags=["Health & Diagnostics"])
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_status = "HEALTHY"
    except Exception as e:
        db_status = f"UNHEALTHY: {str(e)}"

    return {
        "service": settings.SERVICE_NAME,
        "status": "UP",
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "tables_count": 13,
        "transit_integration": {
            "target_url": settings.TRANSPORTATION_SERVICE_URL,
            "timeout_seconds": settings.TRANSPORTATION_TIMEOUT_SECONDS,
        },
    }


@app.get("/health/liveness", tags=["Health & Diagnostics"])
def liveness():
    return {"status": "ALIVE"}


@app.get("/health/readiness", tags=["Health & Diagnostics"])
def readiness(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "READY"}


@app.get("/", tags=["Root"])
def root():
    return {
        "service": "Student Mobility & Lifestyle Platform - Food Microservice",
        "version": "1.0.0",
        "documentation": "/docs",
        "api_v1_base": "/api/v1/food",
    }


# Mount canonical platform microservice route prefix
app.include_router(api_v1_router, prefix="/api/v1/food")
