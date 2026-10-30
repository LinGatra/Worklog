from app.models.business_event_log import LogAction
from app.schemas.domain_types import LimitedIntID
from app.schemas.schemas_config import Config


class CreateLogDB(Config):
    entity: str
    entity_id: LimitedIntID
    action: LogAction
    changes: dict | None
