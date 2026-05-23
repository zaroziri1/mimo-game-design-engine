"""
Application settings using Pydantic Settings.

All configuration is loaded from environment variables or .env file.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """MiMo Game Design Engine configuration."""

    # Application
    app_name: str = Field(default="MiMo Game Design Engine", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Enable debug mode")

    # Server
    host: str = Field(default="0.0.0.0", description="Server bind host")
    port: int = Field(default=8000, description="Server bind port")

    # MiMo LLM
    mimo_api_url: str = Field(default="https://api.nousresearch.com/v1", description="MiMo API base URL")
    mimo_api_key: str = Field(default="sk-placeholder", description="MiMo API key")
    mimo_model: str = Field(default="mimo-v2.5-pro", description="MiMo model identifier")
    mimo_max_tokens: int = Field(default=4096, description="Max tokens per LLM request")
    mimo_temperature: float = Field(default=0.7, description="LLM temperature")

    # CORS
    cors_origins: list[str] = Field(default=["*"], description="Allowed CORS origins")

    # Pipeline
    pipeline_timeout_seconds: int = Field(default=300, description="Pipeline execution timeout")

    model_config = {
        "env_prefix": "MIMO_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
    }


@lru_cache()
def get_settings() -> Settings:
    """Return cached application settings singleton."""
    return Settings()
