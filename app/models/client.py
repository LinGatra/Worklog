"""Модель клиента."""

from sqlalchemy import Boolean, CheckConstraint, Integer, String, false as sa_false
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base_model import Base


class Client(Base):
    """Клиент, которому оказываются услуги."""

    __tablename__ = 'client'

    id: Mapped[int] = mapped_column('client_id', Integer, primary_key=True)
    # Нормализованное отображаемое имя (см. app/limitations.py)
    client_name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    # Упрощённое имя для поиска: латиница в нижнем регистре и цифры. Не уникально
    name_alias: Mapped[str] = mapped_column(String, nullable=False)
    # Признак мягкого удаления
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=sa_false())

    __table_args__ = (
        CheckConstraint('client_id >= 1', name='id_can_not_be_less_than_1'),
        CheckConstraint('length(client_name) >= 1', name='name_can_not_be_empty'),
    )
