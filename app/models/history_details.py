"""Модель строки записи журнала."""

from __future__ import annotations

from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import Base
from app.models.history import History
from app.models.offering import Offering


class HistoryDetails(Base):
    """Строка записи журнала: одна оказанная услуга и её цена."""

    __tablename__ = 'history_details'

    id: Mapped[int] = mapped_column('detail_id', Integer, primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey(History.id), nullable=False)
    offering_id: Mapped[int] = mapped_column(ForeignKey(Offering.id), nullable=False)
    # Цена на момент записи (с учётом alt_price клиента); не меняется при изменении прайса
    offering_price: Mapped[int] = mapped_column(Integer, nullable=False)

    event: Mapped[History] = relationship('History', back_populates='details')
