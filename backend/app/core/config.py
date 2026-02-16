"""
Environment-based configuration management.
Supports development, testing, and production environments.
"""
import os
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment-based configuration."""
    
    # Application
    APP_NAME: str = "Healthcare ChatBot API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "testing", "production"] = "development"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "sqlite:///./healthcare.db"
    SQLALCHEMY_ECHO: bool = False
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_CACHE_EXPIRY: int = 3600  # 1 hour
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # RAG Configuration
    RAG_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
    RAG_EMBEDDING_DIM: int = 384
    RAG_INDEX_PATH: str = "./data/faiss_index"
    RAG_TOP_K: int = 5
    RAG_SIMILARITY_THRESHOLD: float = 0.7
    
    # LLM Configuration
    GROQ_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    LLM_TIMEOUT: float = 30.0
    LLM_USE_GROQ: bool = True
    
    # TTS Configuration
    ELEVENLABS_API_KEY: str = ""
    
    # CORS
    CORS_ORIGINS: list = ["*"]  # Change in production
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json or standard
    
    class Config:
        """Pydantic settings configuration."""
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Using lru_cache ensures single instance throughout app lifecycle.
    """
    return Settings()


# Environment-specific overrides
def load_environment_config():
    """Load environment-specific settings."""
    env = os.getenv("ENVIRONMENT", "development")
    
    if env == "production":
        return {
            "DEBUG": False,
            "CORS_ORIGINS": os.getenv("CORS_ORIGINS", "").split(","),
            "SQLALCHEMY_ECHO": False,
        }
    elif env == "testing":
        return {
            "DATABASE_URL": "sqlite:///./test.db",
            "REDIS_URL": "redis://localhost:6379/1",
            "DEBUG": True,
        }
    return {}
