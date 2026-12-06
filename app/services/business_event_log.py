"""Аудит изменений справочников (клиенты, услуги, альтернативные цены)."""

from collections.abc import Iterable

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.business_event_logging import LogRepository, log_repository
from app.models.business_event_log import LogAction, LogEntity
from app.schemas.business_event_log import CreateLogDB
from app.services.build_diff import build_diff

# async def log_event(result, session):
#     changes = build_diff(old={}, new=result.model_dump(mode='json'), fields=data.model_fields_set)
#     data_to_log = CreateLogDB(
#         entity='client',
#         entity_id=result.id,
#         action=LogAction.CREATE,
#         changes=changes,
#     )
#     await log_repository.create(session=session, data=data_to_log)


class AuditLogger:
    """Пишет в `business_event_log` разницу между старым и новым состоянием сущности.

    Вызывается сервисами внутри их транзакции, поэтому запись аудита фиксируется
    (или откатывается) вместе с самим изменением. Если разницы нет, запись не создаётся.
    Снимки состояния передаются схемами `*Log`.
    """

    def __init__(self, repository: LogRepository) -> None:
        self._repo = repository

    async def created(
        self,
        *,
        session: AsyncSession,
        entity: LogEntity,
        entity_id: int,
        new: BaseModel,
        fields: Iterable[str] | None = None,
    ) -> None:
        """Логирует создание. `fields` — какие поля записать (по умолчанию все из `new`)."""
        await self._write(
            session,
            entity,
            entity_id,
            LogAction.CREATE,
            old=None,
            new=new.model_dump(mode='json'),
            fields=fields,
        )

    async def updated(
        self, *, session, entity, entity_id, old: BaseModel, new: BaseModel, fields=None
    ) -> None:
        """Логирует изменение: только поля, значения которых действительно поменялись."""
        await self._write(
            session,
            entity,
            entity_id,
            LogAction.UPDATE,
            old=old.model_dump(mode='json'),
            new=new.model_dump(mode='json'),
            fields=fields,
        )

    async def deleted(self, *, session, entity, entity_id, old: BaseModel) -> None:
        """Логирует удаление: сохраняет последнее состояние сущности."""
        await self._write(
            session,
            entity,
            entity_id,
            LogAction.DELETE,
            old=old.model_dump(mode='json'),
            new=None,
            fields=None,
        )

    async def _write(self, session, entity, entity_id, action, *, old, new, fields) -> None:
        diff = build_diff(old=old, new=new, fields=fields)
        if diff:
            await self._repo.create(
                session=session,
                data=CreateLogDB(
                    entity=entity,
                    entity_id=entity_id,
                    action=action,
                    changes=diff,
                ),
            )


audit = AuditLogger(log_repository)
