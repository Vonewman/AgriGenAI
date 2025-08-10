import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Configuration settings for AgriGenAI application."""

    # Groq API settings
    groq_api_key: Optional[str] = None
    groq_model: str = "meta-llama/llama-4-scout-17b-16e-instruct"

    # Image processing settings
    max_image_size_mb: int = 10
    max_image_width: int = 1024
    max_image_height: int = 1024

    # Logging settings
    log_level: str = "INFO"

    # API settings
    api_title: str = "AgriGenAI API"
    api_description: str = "API pour l'analyse de maladies des plantes"
    api_version: str = "1.0.0"

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
