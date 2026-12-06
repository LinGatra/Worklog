"""Зависимости FastAPI."""

from fastapi import Request


async def db_connect(request: Request):
    """Отдаёт новую сессию БД на время запроса.

    Транзакцию сессия не открывает: это делает сервис через `session.begin()`.
    """
    async_session_factory = request.app.state.session_factory
    async with async_session_factory() as session:
        yield session
