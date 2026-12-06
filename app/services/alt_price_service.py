"""Бизнес-логика альтернативных (VIP) цен."""

from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.alt_price_repository import alt_price_repository
from app.db.repositories.client_repository import client_repository
from app.db.repositories.offering_repository import offering_repository
from app.exception_handling.domain_exceptions import NotFound
from app.models.business_event_log import LogEntity
from app.schemas.alt_price import AltPriceCreate, AltPriceLog, AltPriceRead, AltPriceUpdate
from app.services.business_event_log import audit


class AltPriceService:
    """Операции с альтернативными ценами.

    Каждый метод выполняется в одной транзакции вместе с записью аудита.
    """

    entity = LogEntity.ALT_PRICE

    async def create(self, *, session: AsyncSession, data: AltPriceCreate) -> AltPriceRead:
        """Создаёт запись и пишет аудит.

        Raises:
            NotFound: клиента или услуги нет, либо они удалены.
            UniqueConstraintViolation: для этой пары клиент + услуга цена уже задана.
        """
        async with session.begin():
            client = await client_repository.get(session=session, id=data.client_id)
            offering = await offering_repository.get(session=session, id=data.offering_id)
            if not (client and offering):
                raise NotFound
            new = await alt_price_repository.create(session=session, data=data)

            await audit.created(
                session=session,
                entity=self.entity,
                entity_id=new.id,
                new=AltPriceLog.model_validate(new),
                fields=data.model_fields_set,
            )
            return AltPriceRead.model_validate(new)

    async def get(self, *, session: AsyncSession, id: int) -> AltPriceRead:
        """Возвращает запись по id.

        Raises:
            NotFound: записи нет.
        """
        async with session.begin():
            alt_price = await alt_price_repository.get(session=session, id=id)
            if alt_price:
                return AltPriceRead.model_validate(alt_price)
            else:
                raise NotFound

    async def get_page(self, *, session: AsyncSession) -> Sequence[AltPriceRead]:
        """Возвращает все записи, по возрастанию id."""
        async with session.begin():
            alt_prices = await alt_price_repository.get_page(session=session)
            return [AltPriceRead.model_validate(alt_price) for alt_price in alt_prices]

    async def update(self, *, session: AsyncSession, id: int, data: AltPriceUpdate) -> AltPriceRead:
        """Частично изменяет запись и пишет аудит.

        Raises:
            NotFound: записи нет.
        """
        async with session.begin():
            values = data.model_dump(exclude_unset=True)

            db_data = AltPriceUpdate(**values)
            old = await alt_price_repository.get_for_update(session=session, id=id)
            if old:
                old_log = AltPriceLog.model_validate(old)
                new = await alt_price_repository.update(session=session, db_obj=old, data=db_data)
                new_log = AltPriceLog.model_validate(new)
                await audit.updated(
                    session=session,
                    entity=self.entity,
                    entity_id=id,
                    old=old_log,
                    new=new_log,
                )
                return AltPriceRead.model_validate(new)
            else:
                raise NotFound

    async def delete(self, *, session: AsyncSession, id: int) -> None:
        """Физически удаляет цену (дальше для клиента действует базовая цена) и пишет аудит.

        Raises:
            NotFound: записи нет.
        """
        async with session.begin():
            old = await alt_price_repository.get_for_update(session=session, id=id)
            if old:
                await audit.deleted(
                    session=session,
                    entity=self.entity,
                    entity_id=id,
                    old=AltPriceLog.model_validate(old),
                )
                await alt_price_repository.delete(session=session, id=id)
            else:
                raise NotFound('Nothing to delete')


alt_price_service = AltPriceService()
