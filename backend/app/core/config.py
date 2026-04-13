from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Intelligent News Aggregator API"
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "news_aggregator"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    OPENAI_API_KEY: str = ""
    
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_WHATSAPP_NUMBER: str = "whatsapp:+14155238886"

    class Config:
        env_file = "../.env"

settings = Settings()
