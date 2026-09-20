import os
from pathlib import Path
from typing import List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings

# Resolve paths
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
ROOT_DIR = BACKEND_DIR.parent
ENV_PATH = ROOT_DIR / ".env" if (ROOT_DIR / ".env").exists() else BACKEND_DIR / ".env"

class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    APP_NAME: str = "Digital Footprint Intelligence"
    APP_VERSION: str = "1.0.0"
    APP_URL: str = "http://localhost:3000"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    TIMEZONE: str = "UTC"

    # Server
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
    ]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1", "0.0.0.0"]

    # Security & Auth
    SECRET_KEY: str = "neurax-hackathon-2026-evaluation-secret-key-secure-seed-9823472"
    JWT_SECRET: str = "neurax-hackathon-jwt-token-signing-key-eval-stage-3849102"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    COOKIE_SECURE: bool = False
    COOKIE_HTTPONLY: bool = True
    COOKIE_SAMESITE: str = "lax"
    ADMIN_EMAIL: str = "evaluator@neurax.local"
    ADMIN_DEFAULT_PASSWORD: str = "NeuraxEvaluation2026!"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./footprint_intelligence.db"
    FALLBACK_SQLITE_URL: str = "sqlite+aiosqlite:///./footprint_intelligence.db"
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30

    # Queue & Worker
    USE_IN_MEMORY_QUEUE: bool = True
    REDIS_URL: str = "redis://localhost:6379/0"
    WORKER_CONCURRENCY: int = 4
    WORKER_TIMEOUT_SECONDS: int = 60

    # Object Storage
    STORAGE_BACKEND: str = "local"
    STORAGE_LOCAL_DIR: str = "./data/storage"
    STORAGE_BUCKET_NAME: str = "footprint-artifacts"
    SIGNED_URL_EXPIRATION_SECONDS: int = 300

    # AI Model
    AI_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str = "mock-or-insert-gemini-api-key-here"
    GEMINI_MODEL: str = "gemini-2.5-flash"
    LLM_TEMPERATURE: float = 0.1
    LLM_TIMEOUT_SECONDS: int = 15

    # Source Policies
    APPROVED_SOURCES: List[str] = [
        "github",
        "linkedin_public",
        "youtube",
        "event_profile",
        "company_roster",
    ]
    SOURCE_RATE_LIMIT_PER_MINUTE: int = 30
    SOURCE_REQUEST_TIMEOUT_SECONDS: int = 10
    SOURCE_CIRCUIT_BREAKER_FAILURE_THRESHOLD: int = 5
    SOURCE_CIRCUIT_BREAKER_RECOVERY_SECONDS: int = 60

    # SSRF & Network Protection
    SSRF_PROTECTION_ENABLED: bool = True
    SSRF_BLOCKED_CIDRS: List[str] = [
        "10.0.0.0/8",
        "172.16.0.0/12",
        "192.168.0.0/16",
        "127.0.0.0/8",
        "169.254.169.254/32",
        "0.0.0.0/8",
    ]
    SSRF_ALLOWED_PROTOCOLS: List[str] = ["https", "http"]
    SSRF_MAX_REDIRECTS: int = 3

    # Privacy & Retention
    REQUIRE_CONSENT_CONFIRMATION: bool = True
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_MIME_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    MAX_IMAGE_PIXELS: int = 16777216
    INPUT_IMAGE_RETENTION_HOURS: int = 24
    DERIVED_REPORT_RETENTION_HOURS: int = 72
    AUDIT_LOG_RETENTION_DAYS: int = 90
    ALLOW_ANALYTICS_COLLECTION: bool = False

    # Evaluation & Fixtures
    EVALUATION_MODE: bool = True
    DEMO_FIXTURE_PERSON: str = "alex_vance"
    DEMO_AMBIGUOUS_FIXTURE: str = "alex_vance_ambiguous"
    ENABLE_MOCK_SOURCES_FALLBACK: bool = True

    class Config:
        env_file = str(ENV_PATH)
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
