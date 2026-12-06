"""Бизнес-логика клиентов."""

from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.client_repository import client_repository
from app.exception_handling.domain_exceptions import NotFound
from app.limitations import _FIELDS, make_alias
from app.models.business_event_log import LogEntity
from app.schemas.client import (
    ClientCreate,
    ClientCreateDB,
    ClientLog,
    ClientRead,
    ClientUpdate,
    ClientUpdateDB,
)
from app.services.business_event_log import audit


class ClientService:
    """Операции с клиентами.

    Каждый метод выполняется в одной транзакции вместе с записью аудита.
    """

    entity = LogEntity.CLIENT

    async def create(self, *, session: AsyncSession, data: ClientCreate) -> ClientRead:
        """Создаёт запись (вычисляет `name_alias` из имени) и пишет аудит.

        Raises:
            UniqueConstraintViolation: клиент с таким именем уже есть.
        """
        values = data.model_dump()
        values['name_alias'] = make_alias(str_in=data.client_name, field_name=_FIELDS.CLIENT_NAME)
        db_data = ClientCreateDB(**values)

        async with session.begin():
            client = await client_repository.create(session=session, data=db_data)

            await audit.created(
                session=session,
                entity=self.entity,
                entity_id=client.id,
                new=ClientLog.model_validate(client),
                fields=data.model_fields_set,
            )
            return ClientRead.model_validate(client)

    async def get(self, *, session: AsyncSession, id: int) -> ClientRead:
        """Возвращает запись по id.

        Raises:
            NotFound: записи нет или она удалена.
        """
        async with session.begin():
            client = await client_repository.get(session=session, id=id)
            if client:
                return ClientRead.model_validate(client)
            else:
                raise NotFound

    async def get_page(self, *, session: AsyncSession) -> Sequence[ClientRead]:
        """Возвращает все записи, кроме удалённых, по возрастанию id."""
        async with session.begin():
            clients = await client_repository.get_page(session=session)
            return [ClientRead.model_validate(client) for client in clients]

    async def update(self, *, session: AsyncSession, id: int, data: ClientUpdate) -> ClientRead:
        """Частично изменяет запись (вычисляет `name_alias` из имени) и пишет аудит.

        Raises:
            NotFound: записи нет или она удалена.
            UniqueConstraintViolation: клиент с таким именем уже есть.
        """
        values = data.model_dump(exclude_unset=True)

        if data.client_name:
            values['name_alias'] = make_alias(
                str_in=data.client_name, field_name=_FIELDS.CLIENT_NAME
            )

        db_data = ClientUpdateDB(**values)

        async with session.begin():
            old = await client_repository.get_for_update(session=session, id=id)

            if old:
                old_log = ClientLog.model_validate(old)
                new = await client_repository.update(session=session, db_obj=old, data=db_data)
                new_log = ClientLog.model_validate(new)

                await audit.updated(
                    session=session,
                    entity=self.entity,
                    entity_id=id,
                    old=old_log,
                    new=new_log,
                )

                return ClientRead.model_validate(new)
            else:
                raise NotFound

    async def delete(self, *, session: AsyncSession, id: int) -> None:
        """Мягко удаляет клиента (записи журнала со ссылкой на него сохраняются) и пишет аудит.

        Raises:
            NotFound: записи нет или она удалена.
        """
        async with session.begin():
            old = await client_repository.get_for_update(session=session, id=id)
            if old:
                await audit.deleted(
                    session=session,
                    entity=self.entity,
                    entity_id=id,
                    old=ClientLog.model_validate(old),
                )
                await client_repository.delete(session=session, id=id)
            else:
                raise NotFound('Nothing to delete')


client_service = ClientService()
