from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://aman:aman@localhost/financial_reporting"

    class Config:
        env_file = ".env"

settings = Settings()
