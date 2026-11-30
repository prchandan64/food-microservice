import os
from typing import List, Union, Optional
from pydantic import AnyHttpUrl, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SERVICE_NAME: str = "campus-food-service"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1/food"
    ENABLE_DEMO_LOGIN: Optional[bool] = None

    # Database
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgrespassword@localhost:5432/food_db"

    # JWT Authentication & Authorization
    SECRET_KEY: str = "dev_insecure_super_secret_jwt_key_change_in_production_2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    ALLOWED_JWT_AUDIENCES: List[str] = [
        "transportation-service",
        "food-service",
        "campus-platform",
    ]

    # Cross-Service Integration (Transportation)
    TRANSPORTATION_SERVICE_URL: str = "http://localhost:8000"
    TRANSPORTATION_TIMEOUT_SECONDS: float = 1.5

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost",
        "http://localhost:80",
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    @model_validator(mode="after")
    def validate_production_security(self):
        # Default ENABLE_DEMO_LOGIN based on ENVIRONMENT if not explicitly specified
        if self.ENABLE_DEMO_LOGIN is None:
            self.ENABLE_DEMO_LOGIN = (self.ENVIRONMENT.lower() != "production")

        # Reject default / insecure JWT secret in production deployments
        if self.ENVIRONMENT.lower() == "production":
            insecure_defaults = [
                "dev_insecure_super_secret_jwt_key_change_in_production_2026",
                "secret",
                "changeme",
                "default",
            ]
            if not self.SECRET_KEY or self.SECRET_KEY in insecure_defaults or len(self.SECRET_KEY) < 32:
                raise ValueError(
                    "Production deployment rejected: Insecure or default SECRET_KEY detected. "
                    "A strong, unique SECRET_KEY (at least 32 characters) must be configured via environment variable."
                )
        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
