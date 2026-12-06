"""Репозиторий журнала аудита. Записи только добавляются."""

from app.db.repositories.mixins import CreateMixin
from app.models.business_event_log import BusinessEventLog
from app.schemas.business_event_log import CreateLogDB


class LogRepository(CreateMixin[BusinessEventLog, CreateLogDB]):
    model = BusinessEventLog


log_repository = LogRepository()
