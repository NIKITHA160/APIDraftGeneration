import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Sensei Backend"

    # Database connection string
    # Adjust user, password, host, port, and db name as needed
    db_url: str = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:root@localhost:5432/template_design"
)


    # Environment (dev, test, prod)
    env: str = os.getenv("ENV", "dev")

    # JWT / Auth settings (for Azure AD or other OIDC providers)
    jwt_audience: str = os.getenv("JWT_AUD", "api://sensei")
    jwt_issuer: str = os.getenv(
        "JWT_ISS",
        "https://login.microsoftonline.com/<tenant-id>/v2.0"
    )
    jwt_jwks_url: str = os.getenv(
        "JWT_JWKS",
        "https://login.microsoftonline.com/<tenant-id>/discovery/v2.0/keys"
    )

# Instantiate settings once
settings = Settings()
