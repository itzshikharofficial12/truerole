"""App settings, read from environment variables (see .env.example)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://truerole:truerole@localhost:5432/truerole"
    environment: str = "local"
    # Only accounts on this email domain may sign in (college login).
    allowed_email_domain: str = ""
    web_origin: str = "http://localhost:3000"
    api_origin: str = "http://localhost:8000"
    google_client_id: str = ""
    google_client_secret: str = ""
    # Sign in as any email without Google. Works only when environment is also "local".
    dev_sign_in: bool = False


settings = Settings()
