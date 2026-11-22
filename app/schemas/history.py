from datetime import datetime
from typing import Annotated

from pydantic import Field, field_serializer

from app.schemas.domain_types import LimitedIntID
from app.schemas.schemas_config import Config


class HistoryCreate(Config):
    client_id: LimitedIntID
    offering_ids: Annotated[list[LimitedIntID], Field(min_length=1, max_length=100)]


class HistoryRead(Config):
    id: LimitedIntID
    client_id: LimitedIntID
    final_price: int
    created_at: datetime

    @field_serializer('created_at')
    def serialize_created_at(self, value: datetime) -> str:
        return value.strftime('%Y-%m-%d, %H:%M')
