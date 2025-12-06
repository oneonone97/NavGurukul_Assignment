"""
Configuration settings for the AI Interviewer
"""

import os
from typing import Optional
try:
    from pydantic_settings import BaseSettings
except ImportError:
    # Fallback for older versions
    from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # Server settings
    host: str = "0.0.0.0"
    port: int = 8000

    # AI API Keys (set via environment variables)
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = os.getenv("ANTHROPIC_API_KEY")

    # Speech processing settings
    speech_sample_rate: int = 16000
    speech_channels: int = 1
    speech_chunk_size: int = 1024

    # Vision processing settings
    ocr_languages: str = "eng"
    screen_capture_fps: int = 2
    image_quality: int = 85

    # Interview settings
    max_questions_per_session: int = 10
    question_timeout_seconds: int = 120
    follow_up_questions_max: int = 3

    # Evaluation weights
    technical_depth_weight: float = 0.3
    clarity_weight: float = 0.25
    originality_weight: float = 0.25
    implementation_weight: float = 0.2

    # File paths
    data_dir: str = "data"
    logs_dir: str = "logs"
    models_dir: str = "models"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
