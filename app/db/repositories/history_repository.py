"""Репозиторий журнала оказанных услуг (`history` + `history_details`)."""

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
    """Записи журнала. Изменение и удаление записей пока не реализованы."""

    model = History

    async def _get_prices(
        self, *, session: AsyncSession, client_id: LimitedIntID, offering_ids: list[LimitedIntID]
    ) -> dict[int, int]:
        """Возвращает цены услуг для клиента: `{offering_id: цена}`.

        Если у клиента есть альтернативная цена (`alt_price`), берётся она,
        иначе — базовая цена услуги.

        Raises:
            NotFound: какой-то из услуг нет или она удалена.
        """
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

    async def create(self, *, session: AsyncSession, data: HistoryCreate) -> History:
        """Создаёт запись журнала и её строки.

        Для каждой услуги в `history_details` сохраняется цена на момент записи,
        поэтому последующее изменение прайса не меняет историю. Повторяющиеся
        `offering_ids` дают отдельные строки и учитываются в сумме каждый раз.
        `final_price` — сумма цен всех строк.

        Существование клиента здесь не проверяется — это делает сервис.

        Raises:
            NotFound: какой-то из услуг нет или она удалена.
            ForeignKeyViolation: клиента нет в БД.
        """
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
