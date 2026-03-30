from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings from environment variables"""

    PORT: int = 3001
    DEBUG: bool = False
    DB_PATH: str = "./data/phishsim.db"
    JWT_SECRET: str = "your-super-secret-jwt-key-change-in-production"
    JWT_EXPIRES_IN: int = 86400  # 24 hours in seconds
    APP_URL: str = "http://localhost:3001"

    # SMTP Configuration
    SMTP_HOST: str = "smtp.example.com"
    SMTP_PORT: int = 587
    SMTP_SECURE: bool = False
    SMTP_USER: str = "your-email@example.com"
    SMTP_PASS: str = "your-password"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
