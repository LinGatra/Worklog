from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.client_repository import client_repository
from app.db.repositories.history_repository import history_repository
from app.exception_handling.domain_exceptions import NotFound
from app.schemas.history import HistoryCreate, HistoryRead


class HistoryService:
    async def create(self, *, session: AsyncSession, data: HistoryCreate) -> HistoryRead:
        async with session.begin():
            client = await client_repository.get(session=session, id=data.client_id)
            if not client:
                raise NotFound

            event = await history_repository.create(session=session, data=data)
            return HistoryRead.model_validate(event)

    async def get(self, *, session: AsyncSession, id: int) -> HistoryRead:
        async with session.begin():
            event = await history_repository.get(session=session, id=id)
            if event:
                return HistoryRead.model_validate(event)
            else:
                raise NotFound

    async def get_page(self, *, session: AsyncSession) -> Sequence[HistoryRead]:
        async with session.begin():
            events = await history_repository.get_page(session=session)
            return [HistoryRead.model_validate(event) for event in events]


history_service = HistoryService()
