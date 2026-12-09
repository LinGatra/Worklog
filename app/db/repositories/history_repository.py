"""Репозиторий журнала оказанных услуг (`history` + `history_details`)."""

from sqlalchemy import Sequence, and_, asc, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.mixins import (
    BaseRepository,
    ReadMixin,
)
from app.exception_handling.domain_exceptions import NotFound
from app.exception_handling.mapping import map_integrity_error
from app.models.alt_price import AltPrice
from app.models.history import History
from app.models.history_details import HistoryDetails
from app.models.offering import Offering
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

        query = (
            select(
                Offering.id.label('id'),
                func.coalesce(AltPrice.alt_price, Offering.offering_price).label('price'),
            )
            .outerjoin(
                AltPrice,
                and_(
                    AltPrice.offering_id == Offering.id,
                    AltPrice.client_id == client_id,
                ),
            )
            .where(
                Offering.id.in_(offering_ids),
                Offering.is_deleted.is_(False),
            )
        )

        rows = (await session.execute(query)).all()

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


class HistoryDetailsRepository(BaseRepository):
    """Детали журнала. Только чтение."""

    model = HistoryDetails

    async def get_details(self, *, session: AsyncSession, event_id: int) -> Sequence:
        """Возвращает все записи, отсортированные по id. Пагинации пока нет."""
        return (
            (
                await session.execute(
                    select(self.model)
                    .where(self.model.event_id == event_id)
                    .order_by(asc(self.model.id))
                )
            )
            .scalars()
            .all()
        )


history_repository = HistoryRepository()
history_details_repository = HistoryDetailsRepository()
