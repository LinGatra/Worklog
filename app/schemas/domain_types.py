"""Общие типы полей с ограничениями, используемые в схемах."""

from typing import Annotated

from pydantic import Field

# Идентификатор записи (в пути запроса и в телах)
LimitedIntID = Annotated[int, Field(ge=1, le=1_000_000)]

# Ограничения длины для названий; набор допустимых символов проверяется в app/limitations.py

ClientName = Annotated[
    str,
    Field(
        min_length=1,
        max_length=100,
        description='Only latin, cyrillic, numeric and punctuation symbols.',
    ),
]

OfferingName = Annotated[
    str,
    Field(
        min_length=1,
        max_length=100,
        description='Only latin, cyrillic, numeric and punctuation symbols.',
    ),
]

# Альтернативная цена может быть нулевой (бесплатная услуга для клиента),
# базовая цена услуги — только положительная
AltPrice = Annotated[
    int, Field(ge=0, le=1_000_000, description='Price must be in range between 0 and 1.000.000')
]

OfferingPrice = Annotated[
    int, Field(gt=0, le=1_000_000, description='Price must be in range between 0 and 1.000.000')
]
