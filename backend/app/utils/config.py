import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Explicitly load .env file from the current working directory
load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = "Sales Insight Automator"
    API_V1_STR: str = "/api/v1"
    
    # Gemini API
    GEMINI_API_KEY: str = ""
    
    # SMTP Settings
    SMTP_SERVER: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    
    # File Upload Limits
    MAX_UPLOAD_SIZE_MB: int = 5
    
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        extra = "ignore"

settings = Settings()
