# ============================================================================
# Ecuador Data Guard - Settings
# ============================================================================

import os
from typing import Optional
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Configuración global de la aplicación.
    
    Lee variables de entorno y proporciona valores por defecto.
    """
    
    # App
    APP_NAME: str = "Ecuador Data Guard"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://admin:changeme@localhost:5432/ecuador_data_guard"
    )
    
    # JWT
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY", 
        "changeme-in-production-use-openssl-rand-hex-32"
    )
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    
    # Ollama
    OLLAMA_HOST: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    
    # ChromaDB
    CHROMA_PERSIST_DIR: str = os.getenv(
        "CHROMA_PERSIST_DIR", 
        "./backend/data/chroma_db"
    )
    
    # Email (SMTP)
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "noreply@localhost")
    EMAIL_FROM_NAME: str = os.getenv("EMAIL_FROM_NAME", "Ecuador Data Guard")
    
    # Rate Limiting
    RATE_LIMIT_ADMIN: int = int(os.getenv("RATE_LIMIT_ADMIN", "1000"))
    RATE_LIMIT_DPD: int = int(os.getenv("RATE_LIMIT_DPD", "200"))
    RATE_LIMIT_EMPRESA_ADMIN: int = int(os.getenv("RATE_LIMIT_EMPRESA_ADMIN", "50"))
    RATE_LIMIT_EMPRESA_USER: int = int(os.getenv("RATE_LIMIT_EMPRESA_USER", "30"))
    RATE_LIMIT_CONSULTOR: int = int(os.getenv("RATE_LIMIT_CONSULTOR", "100"))
    
    # File Upload
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "5"))
    ALLOWED_EXTENSIONS: str = os.getenv(
        "ALLOWED_EXTENSIONS", 
        ".pdf,.png,.jpg,.jpeg"
    )
    
    # CORS
    CORS_ORIGINS: str = os.getenv(
        "CORS_ORIGINS", 
        "http://localhost:3000"
    )
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = os.getenv("LOG_FORMAT", "console")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Retorna configuración cacheada."""
    return Settings()


# Instancia global de configuración
settings = get_settings()
