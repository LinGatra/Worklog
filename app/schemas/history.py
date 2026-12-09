"""Схемы журнала оказанных услуг."""

from datetime import datetime
from typing import Annotated

from pydantic import Field, field_serializer

from app.schemas.domain_types import LimitedIntID
from app.schemas.schemas_config import Config


class HistoryCreate(Config):
    """Тело запроса на создание записи. Цены не передаются — сервер берёт их из прайса."""

    client_id: LimitedIntID
    # От 1 до 100 услуг; повторы допустимы и учитываются в сумме каждый раз
    offering_ids: Annotated[list[LimitedIntID], Field(min_length=1, max_length=100)]


class HistoryRead(Config):
    """Запись журнала в ответе API. Строки записи (history_details) пока не возвращаются."""

    id: LimitedIntID
    client_id: LimitedIntID
    final_price: int
    created_at: datetime

    @field_serializer('created_at')
    def serialize_created_at(self, value: datetime) -> str:
        """Формат `ГГГГ-ММ-ДД, ЧЧ:ММ`, без часового пояса."""
        return value.strftime('%Y-%m-%d, %H:%M')


class HistoryDetailRead(Config):
    id: LimitedIntID
    event_id: LimitedIntID
    offering_id: LimitedIntID
    offering_price: int
