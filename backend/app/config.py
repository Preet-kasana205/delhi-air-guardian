from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    WAQI_API_TOKEN: str
    REDIS_URL: str = "redis://localhost:6379"
    SECRET_KEY: str
    ENVIRONMENT: str = "development"

    class Config:
        env_file = ".env"

settings = Settings()