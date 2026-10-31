from datetime import datetime

from app.schemas.domain_types import LimitedIntID
from app.schemas.schemas_config import Config


class HistoryCreate(Config):
    client_id: LimitedIntID
    offering_ids: list[LimitedIntID]


class HistoryRead(Config):
    id: LimitedIntID
    client_id: LimitedIntID
    final_price: int
    created_at: datetime
