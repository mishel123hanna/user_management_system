from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # API Settings
    API_VERSION: str = "v1"
    API_PREFIX: str = f"/api/{API_VERSION}"
    # Project Information
    PROJECT_NAME: str = "User Management System"
    PROJECT_DESCRIPTION: str = "backend for user management system"
    CONTACT_NAME: str = "Mishel Hanna"
    CONTACT_URL: str = "https://github.com/mishel123hanna"
    CONTACT_EMAIL: str = "mishelhanna3@gmail.com"
    # TERMS_OF_SERVICE: str = "https://example.com/tos"

    ENVIRONMENT: str = ""
    # Database Settings
    DATABASE_URL: str = "sqlite:///test.db"
    # Security Settings
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRY: int = 2

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# print(Path(__name__).resolve().parent / ".env")
settings = Settings()
