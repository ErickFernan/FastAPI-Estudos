from pydantic_settings import BaseSettings
from pydantic import ConfigDict

# from sqlalchemy.ext.declarative import declarative_base # ANTIGO
from sqlalchemy.orm import DeclarativeBase

from typing import ClassVar


class Settings(BaseSettings):
    """
    Configurações gerais usadas na aplicação
    """

    API_V1_STR: str = '/api/v1'
    DB_URL: str = "postgresql+asyncpg://fastapiuser:fastapipassword@172.17.0.1:5444/fastapi_db"

    model_config = ConfigDict(case_sensitive=True)


settings = Settings()
