"""
Application Settings & Configuration Management
================================================

Centralized configuration using Pydantic Settings with environment variable support.
All settings are loaded from environment variables or .env file.
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    """Database configuration."""
    
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(default="bankmind_db", alias="POSTGRES_DB")
    postgres_user: str = Field(default="bankmind", alias="POSTGRES_USER")
    postgres_password: str = Field(default="bankmind_secure_pass", alias="POSTGRES_PASSWORD")
    duckdb_path: str = Field(default="./data/analytics.duckdb", alias="DUCKDB_PATH")
    
    @property
    def postgres_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )
    
    @property
    def postgres_sync_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    model_config = {"env_prefix": "", "extra": "ignore"}


class RedisSettings(BaseSettings):
    """Redis configuration for caching and message broker."""
    
    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_password: Optional[str] = Field(default=None, alias="REDIS_PASSWORD")
    redis_db: int = Field(default=0, alias="REDIS_DB")
    
    @property
    def redis_url(self) -> str:
        auth = f":{self.redis_password}@" if self.redis_password else ""
        return f"redis://{auth}{self.redis_host}:{self.redis_port}/{self.redis_db}"

    model_config = {"env_prefix": "", "extra": "ignore"}


class SecuritySettings(BaseSettings):
    """Security and authentication configuration."""
    
    jwt_secret_key: str = Field(
        default="bankmind-super-secret-key-change-in-production",
        alias="JWT_SECRET_KEY"
    )
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expiration_minutes: int = Field(default=60, alias="JWT_EXPIRATION_MINUTES")
    encryption_key: str = Field(
        default="bankmind-encryption-key-32bytes!!",
        alias="ENCRYPTION_KEY"
    )
    cors_origins: str = Field(default="http://localhost:3000,http://localhost:8501", alias="CORS_ORIGINS")
    
    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    model_config = {"env_prefix": "", "extra": "ignore"}


class ModelSettings(BaseSettings):
    """ML Model configuration."""
    
    model_storage_path: str = Field(default="./models", alias="MODEL_STORAGE_PATH")
    model_version: str = Field(default="v1.0.0", alias="MODEL_VERSION")
    enable_drift_monitoring: bool = Field(default=True, alias="ENABLE_DRIFT_MONITORING")
    drift_threshold: float = Field(default=0.1, alias="DRIFT_THRESHOLD")
    training_batch_size: int = Field(default=1024, alias="TRAINING_BATCH_SIZE")
    max_training_epochs: int = Field(default=100, alias="MAX_TRAINING_EPOCHS")

    model_config = {"env_prefix": "", "extra": "ignore"}


class CelerySettings(BaseSettings):
    """Celery task queue configuration."""
    
    celery_broker_url: str = Field(default="redis://localhost:6379/1", alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://localhost:6379/2", alias="CELERY_RESULT_BACKEND")
    celery_task_always_eager: bool = Field(default=False, alias="CELERY_TASK_ALWAYS_EAGER")

    model_config = {"env_prefix": "", "extra": "ignore"}


class Settings(BaseSettings):
    """Master application settings aggregating all sub-configurations."""
    
    # Application
    app_name: str = Field(default="BankMind AI Suite", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=True, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    
    # Sub-configurations
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    models: ModelSettings = Field(default_factory=ModelSettings)
    celery: CelerySettings = Field(default_factory=CelerySettings)
    
    # Agent settings
    agent_timeout_seconds: int = Field(default=300, alias="AGENT_TIMEOUT_SECONDS")
    max_concurrent_agents: int = Field(default=10, alias="MAX_CONCURRENT_AGENTS")
    agent_retry_count: int = Field(default=3, alias="AGENT_RETRY_COUNT")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings singleton."""
    return Settings()
