from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.history_repository import history_repository
from app.exception_handling.domain_exceptions import NotFound
from app.schemas.history import HistoryCreate, HistoryRead


class HistoryService:
    async def create(self, *, session: AsyncSession, data: HistoryCreate) -> HistoryRead:
        async with session.begin():
            client = await history_repository.create(session=session, data=data)
            return HistoryRead.model_validate(client)

    async def get(self, *, session: AsyncSession, id: int) -> HistoryRead:
        async with session.begin():
            client = await history_repository.get(session=session, id=id)
            if client:
                return HistoryRead.model_validate(client)
            else:
                raise NotFound

    async def get_page(self, *, session: AsyncSession) -> Sequence[HistoryRead]:
        async with session.begin():
            clients = await history_repository.get_page(session=session)
            return [HistoryRead.model_validate(client) for client in clients]


history_service = HistoryService()
