"""Настройки приложения из переменных окружения (шаблон — `.env.example`)."""

from typing import Annotated, Literal

from pydantic import Field, computed_field
from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения.

    Значения берутся из переменных окружения, а при их отсутствии — из файла `.env`.
    Все поля без значения по умолчанию обязательны: без них приложение не запустится.
    """

    model_config = SettingsConfigDict(
        env_file='.env',
        env_ignore_empty=True,
        extra='ignore',
    )

    ENVIRONMENT: Literal['dev', 'test', 'prod'] = 'dev'

    # Заготовка под авторизацию: поля обязательны, но пока нигде не используются
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    SECRET_KEY: Annotated[str, Field(min_length=32)]

    # RUN
    APP_HOST: str
    APP_PORT: int

    # postgres
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str

    def _build_url(self, driver: str) -> str:
        """Собирает URL подключения к PostgreSQL для указанного драйвера."""
        return str(
            MultiHostUrl.build(
                scheme=f'postgresql+{driver}',
                username=self.POSTGRES_USER,
                password=self.POSTGRES_PASSWORD,
                host=self.POSTGRES_HOST,
                port=self.POSTGRES_PORT,
                path=self.POSTGRES_DB,
            )
        )

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URL(self) -> str:
        """URL для приложения (асинхронный драйвер asyncpg)."""
        return self._build_url('asyncpg')

    @computed_field
    @property
    def ALEMBIC_DATABASE_URL(self) -> str:
        """URL для миграций Alembic (синхронный драйвер psycopg)."""
        return self._build_url('psycopg')


config = Settings()  # type: ignore
