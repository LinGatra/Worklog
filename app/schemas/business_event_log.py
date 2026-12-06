"""Схемы журнала аудита."""

from app.models.business_event_log import LogAction
from app.schemas.domain_types import LimitedIntID
from app.schemas.schemas_config import Config


class CreateLogDB(Config):
    """Данные для новой записи аудита. `changes` — результат `build_diff`."""

    entity: str
    entity_id: LimitedIntID
    action: LogAction
    changes: dict | None
