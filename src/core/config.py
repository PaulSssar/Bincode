import os
from typing import Optional

from pydantic_settings import BaseSettings
from pydantic import Field
from logging import config as logging_config

from core.logger import LOGGING

logging_config.dictConfig(LOGGING)


class Settings(BaseSettings):
    PROJECT_NAME: str = Field('binlist_service')

    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    DB_NAME: str = Field(default='default')
    DB_USER: str = Field(default='default')
    DB_PASSWORD: str = Field(default='default')
    DB_HOST: str = Field(default='127.0.0.1')
    DB_PORT: int = Field(default=5432)

    BINCODE_NAME: str = 'bincode'
    BINCODE_URL: Optional[str] = Field(default=None)
    BINCODE_API_KEY: Optional[str] = Field(default=None)

    BINLIST_NAME: str = 'binlist'
    BINLIST_URL: Optional[str] = Field(default=None)
    BINLIST_API_KEY: Optional[str] = Field(default=None)

    DEFAULT_BINCODES_SERVICE: str = Field(default=BINLIST_NAME)

    REQUESTS_TIMEOUT: int = Field(default=30)

    INSERT_BINCODES_CHUNK_SIZE: int = Field(default=1000)

    SECRET_KEY: str = Field(default='secret_key')

    @property
    def dsn(self) -> str:
        return (f'postgresql+asyncpg://{settings.DB_USER}:'
                f'{settings.DB_PASSWORD}@{settings.DB_HOST}:'
                f'{settings.DB_PORT}/{settings.DB_NAME}')

    class ConfigDict:
        env_file = '.env'
        env_file_encoding = 'utf-8'


settings = Settings()
