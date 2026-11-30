from sqlalchemy import bindparam, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.mixins import (
    ReadMixin,
)
from app.exception_handling.domain_exceptions import NotFound
from app.exception_handling.mapping import map_integrity_error
from app.models.history import History
from app.models.history_details import HistoryDetails
from app.schemas.domain_types import LimitedIntID
from app.schemas.history import HistoryCreate


class HistoryRepository(ReadMixin[History]):
    model = History

    # собирает словарь {услуга: цена} для списка услуг
    # если одной из переданных услуг нет в списке - вызывает NotFound
    async def _get_prices(
        self, *, session: AsyncSession, client_id: LimitedIntID, offering_ids: list[LimitedIntID]
    ) -> dict[int, int]:
        query = text("""
            select
                o.offering_id as id,
                COALESCE(ap.alt_price, o.offering_price) AS price
            FROM offering o
            LEFT JOIN alt_price ap
                ON ap.offering_id = o.offering_id
                AND ap.client_id = :client_id
            WHERE o.offering_id IN :offering_ids
                AND o.is_deleted = False
        """).bindparams(bindparam('offering_ids', expanding=True))

        rows = (
            await session.execute(query, {'client_id': client_id, 'offering_ids': offering_ids})
        ).all()

        prices = {row.id: row.price for row in rows}

        missing = set(offering_ids) - prices.keys()
        if missing:
            raise NotFound(f'Offerings not found: {sorted(missing)}')
        return prices

    # Создаёт запись в History и HistoryDetails, получая цены для Details из внутренней `_get_prices`
    async def create(self, *, session: AsyncSession, data: HistoryCreate) -> History:
        prices = await self._get_prices(
            session=session, client_id=data.client_id, offering_ids=data.offering_ids
        )
        items = [(oid, prices[oid]) for oid in data.offering_ids]
        final_price = sum((price for _, price in items))
        event = self.model(
            client_id=data.client_id,
            final_price=final_price,
            details=[HistoryDetails(offering_id=oid, offering_price=price) for oid, price in items],
        )
        session.add(event)
        try:
            await session.flush()
        except IntegrityError as e:
            raise map_integrity_error(e) from e
        return event


history_repository = HistoryRepository()
