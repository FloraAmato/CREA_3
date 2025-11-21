from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://crea_user:crea_password@postgres:5432/crea_db"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # OAuth
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None

    # Email
    SMTP_HOST: str = "mailhog"
    SMTP_PORT: int = 1025
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "noreply@crea-app.eu"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8080"

    # External APIs
    GAME_THEORY_API_URL: str = "http://game-theory-api:8000"
    CHATBOT_API_URL: str = "http://chatbot-api:8000"
    BLOCKCHAIN_API_URL: str = "http://blockchain-api:8000"

    # Jitsi
    JITSI_DOMAIN: str = "localhost:8443"

    # Application
    APP_URL: str = "http://localhost:8080"

    # Invitations
    INVITATION_EXPIRE_DAYS: int = 7

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
