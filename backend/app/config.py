from pydantic_settings import BaseSettings
from pydantic import ConfigDict
import os

class Settings(BaseSettings):
    # App Settings
    ENVIRONMENT: str = "development"
    
    # Database Settings
    DATABASE_URL: str = "sqlite:///./career_compass.db"
    
    # Security Settings
    JWT_SECRET_KEY: str = "devsecretkeysomethingrandomandlongenoughforsecurityrules"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # AI/ML Settings
    USE_MOCK_LLM: bool = True
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    
    # Project Paths
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    model_config = ConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
