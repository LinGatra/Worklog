"""Бизнес-логика услуг."""

from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.offering_repository import offering_repository
from app.exception_handling.domain_exceptions import NotFound
from app.limitations import _FIELDS, make_alias
from app.models.business_event_log import LogEntity
from app.schemas.offering import (
    OfferingCreate,
    OfferingCreateDB,
    OfferingLog,
    OfferingRead,
    OfferingUpdate,
    OfferingUpdateDB,
)
from app.services.business_event_log import audit


class OfferingService:
    """Операции с услугами.

    Каждый метод выполняется в одной транзакции вместе с записью аудита.
    """

    entity = LogEntity.OFFERING

    async def create(self, *, session: AsyncSession, data: OfferingCreate) -> OfferingRead:
        """Создаёт запись (вычисляет `name_alias` из названия) и пишет аудит.

        Raises:
            UniqueConstraintViolation: услуга с таким названием уже есть.
        """
        values = data.model_dump()
        values['name_alias'] = make_alias(
            str_in=data.offering_name, field_name=_FIELDS.OFFERING_NAME
        )

        db_data = OfferingCreateDB(**values)

        async with session.begin():
            offering = await offering_repository.create(session=session, data=db_data)

            await audit.created(
                session=session,
                entity=self.entity,
                entity_id=offering.id,
                new=OfferingLog.model_validate(offering),
                fields=data.model_fields_set,
            )
            return OfferingRead.model_validate(offering)

    async def get(self, *, session: AsyncSession, id: int) -> OfferingRead:
        """Возвращает запись по id.

        Raises:
            NotFound: записи нет или она удалена.
        """
        async with session.begin():
            offering = await offering_repository.get(session=session, id=id)
            if offering:
                return OfferingRead.model_validate(offering)
            else:
                raise NotFound

    async def get_page(self, *, session: AsyncSession) -> Sequence[OfferingRead]:
        """Возвращает все записи, кроме удалённых, по возрастанию id."""
        async with session.begin():
            offerings = await offering_repository.get_page(session=session)
            return [OfferingRead.model_validate(offering) for offering in offerings]

    async def update(self, *, session: AsyncSession, id: int, data: OfferingUpdate) -> OfferingRead:
        """Частично изменяет запись (вычисляет `name_alias` из названия) и пишет аудит.

        Raises:
            NotFound: записи нет или она удалена.
            UniqueConstraintViolation: услуга с таким названием уже есть.
        """
        values = data.model_dump(exclude_unset=True)

        if data.offering_name:
            values['name_alias'] = make_alias(
                str_in=data.offering_name, field_name=_FIELDS.OFFERING_NAME
            )

        db_data = OfferingUpdateDB(**values)

        async with session.begin():
            old = await offering_repository.get_for_update(session=session, id=id)

            if old:
                old_log = OfferingLog.model_validate(old)
                new = await offering_repository.update(session=session, db_obj=old, data=db_data)
                new_log = OfferingLog.model_validate(new)

                await audit.updated(
                    session=session,
                    entity=self.entity,
                    entity_id=id,
                    old=old_log,
                    new=new_log,
                )

                return OfferingRead.model_validate(new)
            else:
                raise NotFound

    async def delete(self, *, session: AsyncSession, id: int) -> None:
        """Мягко удаляет услугу (записи журнала со ссылкой на неё сохраняются) и пишет аудит.

        Raises:
            NotFound: записи нет или она удалена.
        """
        async with session.begin():
            old = await offering_repository.get_for_update(session=session, id=id)
            if old:
                await audit.deleted(
                    session=session,
                    entity=self.entity,
                    entity_id=id,
                    old=OfferingLog.model_validate(old),
                )
                await offering_repository.delete(session=session, id=id)
            else:
                raise NotFound('Nothing to delete')


offering_service = OfferingService()
