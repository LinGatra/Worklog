"""Бизнес-логика журнала оказанных услуг."""

from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.client_repository import client_repository
from app.db.repositories.history_repository import history_repository
from app.exception_handling.domain_exceptions import NotFound
from app.schemas.history import HistoryCreate, HistoryRead


class HistoryService:
    """Операции с записями журнала.

    TODO: привязка записей к пользователю (нужна авторизация), отмена записи,
    фильтрация и пагинация в `get_page`.
    """

    async def create(self, *, session: AsyncSession, data: HistoryCreate) -> HistoryRead:
        """Создаёт запись журнала; цены берутся из прайса клиента (см. `HistoryRepository`).

        Raises:
            NotFound: клиента нет или он удалён; какой-то из услуг нет или она удалена.
        """
        async with session.begin():
            client = await client_repository.get(session=session, id=data.client_id)
            if not client:
                raise NotFound

            event = await history_repository.create(session=session, data=data)
            return HistoryRead.model_validate(event)

    async def get(self, *, session: AsyncSession, id: int) -> HistoryRead:
        """Возвращает запись журнала по id.

        Raises:
            NotFound: записи нет.
        """
        async with session.begin():
            event = await history_repository.get(session=session, id=id)
            if event:
                return HistoryRead.model_validate(event)
            else:
                raise NotFound

    async def get_page(self, *, session: AsyncSession) -> Sequence[HistoryRead]:
        """Возвращает все записи журнала по возрастанию id. Фильтров и пагинации пока нет."""
        async with session.begin():
            events = await history_repository.get_page(session=session)
            return [HistoryRead.model_validate(event) for event in events]


history_service = HistoryService()
