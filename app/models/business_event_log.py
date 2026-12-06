"""Модель журнала аудита изменений справочников."""

from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base_model import Base


class LogAction(StrEnum):
    """Тип изменения. `RESTORE` зарезервирован: восстановление удалённых пока не реализовано."""

    CREATE = 'create'
    UPDATE = 'update'
    DELETE = 'delete'
    RESTORE = 'restore'


class LogEntity(StrEnum):
    """Сущности, изменения которых попадают в аудит. Записи журнала (history) не аудируются."""

    CLIENT = 'client'
    OFFERING = 'offering'
    ALT_PRICE = 'alt_price'


class BusinessEventLog(Base):
    """Запись аудита: какая сущность изменилась, как и что именно поменялось."""

    __tablename__ = 'business_event_log'

    id: Mapped[int] = mapped_column('log_id', Integer, primary_key=True)
    # Значение LogEntity
    entity: Mapped[str] = mapped_column(String, nullable=False)
    entity_id: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[LogAction] = mapped_column(Enum(LogAction, name='log_action'), nullable=False)
    # Изменённые поля: {"поле": {"old": ..., "new": ...}} (см. app/services/build_diff.py)
    changes: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
