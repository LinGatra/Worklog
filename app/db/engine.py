"""Инициализация движка и фабрики сессий. Используется PostgreSQL с драйвером asyncpg."""

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from app.config import config


async def init_db(app):
    """Создаёт движок и фабрику сессий и сохраняет их в `app.state`.

    `expire_on_commit=False`: после коммита атрибуты ORM-объектов остаются доступными,
    и их можно сериализовать в ответ без повторного запроса к БД.
    """
    engine: AsyncEngine = create_async_engine(config.SQLALCHEMY_DATABASE_URL, echo=False)
    app.state.engine = engine
    app.state.session_factory = async_sessionmaker(engine, expire_on_commit=False)


async def close_db(app):
    """Закрывает пул соединений при остановке приложения."""
    await app.state.engine.dispose()
