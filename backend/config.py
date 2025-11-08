"""Configuration management for SyncFlow.

Loads and validates environment variables from .env file.
"""
import os
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Flow Production Tracking (ShotGrid) settings
    flow_url: str
    flow_script_name: str
    flow_api_key: str

    # SyncSketch settings
    syncsketch_username: str
    syncsketch_api_key: str

    # Application settings
    frontend_url: str = "http://localhost:5173"
    backend_port: int = 8000

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    def validate_credentials(self) -> dict[str, bool]:
        """Validate that all required credentials are present.

        Returns:
            Dictionary with validation status for each service.
        """
        flow_valid = bool(
            self.flow_url and
            self.flow_script_name and
            self.flow_api_key and
            self.flow_url.startswith("http")
        )

        syncsketch_valid = bool(
            self.syncsketch_username and
            self.syncsketch_api_key
        )

        return {
            "flow": flow_valid,
            "syncsketch": syncsketch_valid,
            "all": flow_valid and syncsketch_valid
        }


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance.

    Returns:
        Settings instance (cached).
    """
    return Settings()


# Convenience function for validation on startup
def validate_config() -> None:
    """Validate configuration and print status.

    Raises:
        ValueError: If any required credentials are missing.
    """
    settings = get_settings()
    validation = settings.validate_credentials()

    if not validation["all"]:
        errors = []
        if not validation["flow"]:
            errors.append("Flow Production Tracking credentials are invalid or missing")
        if not validation["syncsketch"]:
            errors.append("SyncSketch credentials are invalid or missing")

        error_msg = "\n".join(errors)
        raise ValueError(
            f"Configuration validation failed:\n{error_msg}\n\n"
            f"Please check your .env file and ensure all credentials are set correctly."
        )

    print("✓ Configuration validated successfully")
    print(f"  - Flow URL: {settings.flow_url}")
    print(f"  - SyncSketch Username: {settings.syncsketch_username}")
    print(f"  - Backend Port: {settings.backend_port}")


# Convenience instance for easy import
settings = get_settings()
