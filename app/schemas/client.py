"""Схемы клиентов.

Суффиксы (одинаковы для клиентов, услуг и цен):
- `Create` — тело запроса на создание;
- `CreateDB` — данные для записи в БД (с вычисленным `name_alias`);
- `Read` — ответ API;
- `Update` — тело запроса на частичное изменение (хотя бы одно поле, `null` запрещён);
- `UpdateDB` — данные для изменения в БД;
- `Log` — снимок полей для журнала аудита.
"""

from pydantic import field_validator, model_validator

from app.limitations import _FIELDS, normalize_for_ui
from app.schemas.domain_types import ClientName, LimitedIntID
from app.schemas.schemas_config import Config


class ClientBase(Config):
    client_name: ClientName


class ClientCreate(ClientBase):
    @field_validator('client_name')
    @classmethod
    def check_name(cls, value: str | None) -> str:
        """Нормализует имя; при недопустимых символах бросает `DomainValidationException`."""
        if value is None:
            raise ValueError('client_name cannot be null')
        return normalize_for_ui(str_in=value, field_name=_FIELDS.CLIENT_NAME)


class ClientCreateDB(ClientBase):
    name_alias: str


class ClientRead(ClientBase):
    id: LimitedIntID


class ClientUpdate(Config):
    client_name: ClientName | None = None

    @field_validator('client_name')
    @classmethod
    def check_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError('client_name cannot be null')
        return normalize_for_ui(str_in=value, field_name=_FIELDS.CLIENT_NAME)

    @model_validator(mode='after')
    def at_least_one_field(self):
        if not self.model_fields_set:
            raise ValueError('at least one field must be provided')
        return self


class ClientUpdateDB(ClientUpdate):
    name_alias: str | None = None

    @model_validator(mode='after')
    def alias_follows_name(self):
        """Имя и alias меняются только вместе, чтобы alias не разошёлся с именем."""
        if (self.client_name is None) != (self.name_alias is None):
            raise ValueError('client_name and name_alias must be provided together')
        return self


class ClientLog(Config):
    client_name: ClientName | None = None
