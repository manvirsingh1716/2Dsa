"""
Configuration management for Manim Video Generator API.
Loads settings from environment variables using Pydantic BaseSettings.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Manim Video Generator"
    debug: bool = False
    flask_env: str = "production"
    
    # Database
    database_url: str = "sqlite:///./manim.db"
    
    # API Configuration
    allowed_origins: str = "http://localhost:3000,http://localhost:3001"
    
    # Gemini API
    gemini_api_key: str = ""
    
    # File Storage
    manim_output_dir: str = "./media"
    max_video_size_mb: int = 500
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create global settings instance
settings = Settings()
