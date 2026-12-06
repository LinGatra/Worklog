"""Общая конфигурация Pydantic-схем."""

from pydantic import BaseModel, ConfigDict


class Config(BaseModel):
    """Базовая схема: позволяет строить схему из ORM-объекта (`model_validate(orm_obj)`)."""

    model_config = ConfigDict(from_attributes=True)
