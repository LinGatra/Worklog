"""HTTP-эндпоинты журнала оказанных услуг.

Отмены записи (DELETE) и фильтрации пока нет.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import db_connect
from app.schemas.domain_types import LimitedIntID
from app.schemas.history import HistoryCreate, HistoryDetailRead, HistoryRead
from app.services.history import history_service

history: APIRouter = APIRouter(prefix='/history', tags=['History'])


@history.get('', response_model=list[HistoryRead])
async def get_page(session: Annotated[AsyncSession, Depends(db_connect)]):
    return await history_service.get_page(session=session)


@history.get('/{id}', response_model=HistoryRead)
async def get(session: Annotated[AsyncSession, Depends(db_connect)], id: LimitedIntID):
    return await history_service.get(session=session, id=id)


@history.post('', response_model=HistoryRead, status_code=201)
async def create(entry: HistoryCreate, session: Annotated[AsyncSession, Depends(db_connect)]):
    """Создать запись журнала.

    Передаются клиент и список услуг. Цена каждой услуги берётся из прайса:
    индивидуальная цена клиента, если задана, иначе базовая. `final_price` — сумма цен.
    """
    return await history_service.create(session=session, data=entry)


@history.get('/details/{event_id}', response_model=list[HistoryDetailRead])
async def get_details(
    session: Annotated[AsyncSession, Depends(db_connect)], event_id: LimitedIntID
):
    return await history_service.get_details(session=session, event_id=event_id)
