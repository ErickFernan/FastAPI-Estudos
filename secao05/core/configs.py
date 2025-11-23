from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    API_V1_STR: str = '/api/v1'
    DB_URL: str = "postgresql+asyncpg://fastapiuser:fastapipassword@172.17.0.1:5444/fastapi_db"

    model_config = ConfigDict(case_sensitive=True)


settings = Settings()