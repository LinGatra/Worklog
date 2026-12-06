"""Схемы услуг. Значение суффиксов описано в `app/schemas/client.py`."""

from pydantic import field_validator, model_validator

from app.limitations import _FIELDS, normalize_for_ui
from app.schemas.domain_types import LimitedIntID, OfferingName, OfferingPrice
from app.schemas.schemas_config import Config


class OfferingBase(Config):
    offering_name: OfferingName
    offering_price: OfferingPrice


class OfferingCreate(OfferingBase):
    @field_validator('offering_name')
    @classmethod
    def check_name(cls, value: str | None) -> str:
        """Нормализует название; при недопустимых символах бросает `DomainValidationException`."""
        if value is None:
            raise ValueError('offering_name cannot be null')
        return normalize_for_ui(str_in=value, field_name=_FIELDS.OFFERING_NAME)


class OfferingCreateDB(OfferingCreate):
    name_alias: str


class OfferingRead(OfferingCreate):
    id: LimitedIntID


class OfferingUpdate(Config):
    offering_name: OfferingName | None = None
    offering_price: OfferingPrice | None = None

    @field_validator('offering_name')
    @classmethod
    def check_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError('offering_name cannot be null')
        return normalize_for_ui(str_in=value, field_name=_FIELDS.OFFERING_NAME)

    @field_validator('offering_price')
    @classmethod
    def offering_price_not_null(cls, value: int | None) -> int:
        if value is None:
            raise ValueError('offering_price cannot be null')
        return value

    @model_validator(mode='after')
    def at_least_one_field(self):
        if not self.model_fields_set:
            raise ValueError('at least one field must be provided')
        return self


class OfferingUpdateDB(OfferingUpdate):
    name_alias: str | None = None

    @model_validator(mode='after')
    def alias_follows_name(self):
        """Название и alias меняются только вместе, чтобы alias не разошёлся с названием."""
        if (self.offering_name is None) != (self.name_alias is None):
            raise ValueError('offering_name and name_alias must be provided together')
        return self


class OfferingLog(Config):
    offering_name: OfferingName | None = None
    offering_price: OfferingPrice | None = None
