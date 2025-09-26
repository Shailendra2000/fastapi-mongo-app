from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    PORT: str
    MONGO_URI: str
    REDIS_HOST: str
    REDIS_PORT: str
    REDIS_PASSWORD: str
    RATE_LIMIT_PER_MINUTE: str 
    JWT_SECRET: str
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()