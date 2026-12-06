"""Миксины для сборки репозиториев.

Репозиторий получается наследованием нужных миксинов и указанием `model`
(и `deletion` для удаляемых сущностей), см. `client_repository.py`.

Репозитории не управляют транзакциями: они только выполняют `flush`.
Транзакцию открывает и фиксирует сервис (`async with session.begin()`).
"""

from collections.abc import Sequence
from typing import Protocol

from pydantic import BaseModel
from sqlalchemy import Select, asc, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped

from app.db.repositories.delete_strategy import DeletedFilter, DeletionStrategy
from app.exception_handling.domain_exceptions import NotFound
from app.exception_handling.mapping import map_integrity_error


class HasId(Protocol):
    """Модель с первичным ключом `id`."""

    id: Mapped[int]


class BaseRepository[ModelType: HasId]:
    """Базовый репозиторий: хранит ORM-модель, с которой работает."""

    model: type[ModelType]


class DeletionAwareRepository[ModelType: HasId](BaseRepository[ModelType]):
    """Репозиторий сущности, которую можно удалить. Способ удаления задаёт `deletion`."""

    deletion: DeletionStrategy


class CreateMixin[ModelType: HasId, CreateSchemaType: BaseModel](BaseRepository[ModelType]):
    async def create(self, *, session: AsyncSession, data: CreateSchemaType) -> ModelType:
        """Создаёт запись из полей схемы и выполняет `flush`, чтобы получить `id`.

        Raises:
            UniqueConstraintViolation, ForeignKeyViolation, NotNullViolation,
            CheckConstraintViolation: нарушено ограничение БД.
        """
        db_obj = self.model(**data.model_dump())
        session.add(db_obj)
        try:
            await session.flush()
        except IntegrityError as e:
            raise map_integrity_error(e) from e
        return db_obj


class ReadMixin[ModelType: HasId](BaseRepository[ModelType]):
    """Чтение без учёта удаления (для сущностей без soft delete)."""

    async def get(self, *, session: AsyncSession, id: int) -> ModelType:
        """Возвращает запись по id.

        Raises:
            NotFound: записи нет.
        """
        result = (
            await session.execute(select(self.model).where(self.model.id == id))
        ).scalar_one_or_none()

        if result is None:
            raise NotFound

        return result

    async def get_page(self, *, session: AsyncSession) -> Sequence[ModelType]:
        """Возвращает все записи, отсортированные по id. Пагинации пока нет."""
        return (
            (await session.execute(select(self.model).order_by(asc(self.model.id)))).scalars().all()
        )


class DeletionAwareReadMixin[ModelType: HasId](DeletionAwareRepository[ModelType]):
    """Чтение с учётом удаления: по умолчанию удалённые записи не видны."""

    async def get(
        self, *, session: AsyncSession, id: int, deleted: DeletedFilter = DeletedFilter.EXCLUDE
    ) -> ModelType | None:
        """Возвращает запись по id с учётом фильтра `deleted`.

        Несмотря на аннотацию, `None` не возвращается.

        Raises:
            NotFound: записи нет или она не проходит фильтр `deleted`.
        """

        stmt = select(self.model).where(self.model.id == id)
        stmt = self.deletion.apply_read_filter(stmt=stmt, model=self.model, mode=deleted)
        result = (await session.execute(stmt)).scalar_one_or_none()

        if result is None:
            raise NotFound

        return result

    async def get_page(
        self, *, session: AsyncSession, deleted: DeletedFilter = DeletedFilter.EXCLUDE
    ) -> Sequence[ModelType]:
        """Возвращает записи, прошедшие фильтр `deleted`, отсортированные по id."""
        stmt = self.deletion.apply_read_filter(
            stmt=select(self.model).order_by(asc(self.model.id)), model=self.model, mode=deleted
        )
        return (await session.execute(stmt)).scalars().all()


class UpdateMixin[ModelType: HasId, UpdateSchemaType: BaseModel](BaseRepository[ModelType]):
    """Изменение записи. Используется в паре: `get_for_update` → `update`."""

    def _select_for_update(self, id: int) -> Select[tuple[ModelType]]:
        return select(self.model).where(self.model.id == id).with_for_update()

    async def get_for_update(self, *, session: AsyncSession, id: int) -> ModelType | None:
        """Читает запись с блокировкой строки (`SELECT ... FOR UPDATE`) до конца транзакции.

        Returns:
            Запись или `None`, если её нет. В отличие от `get`, `NotFound` не бросается.
        """
        return (await session.execute(self._select_for_update(id))).scalar_one_or_none()

    async def update(
        self, *, session: AsyncSession, db_obj: ModelType, data: UpdateSchemaType
    ) -> ModelType:
        """Применяет к `db_obj` только явно переданные поля схемы и выполняет `flush`.

        Raises:
            UniqueConstraintViolation, ForeignKeyViolation, NotNullViolation,
            CheckConstraintViolation: нарушено ограничение БД.
        """

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(db_obj, field, value)
        try:
            await session.flush()
        except IntegrityError as e:
            raise map_integrity_error(e) from e
        return db_obj


class DeletionAwareUpdateMixin[ModelType: HasId, UpdateSchemaType: BaseModel](
    DeletionAwareRepository[ModelType], UpdateMixin[ModelType, UpdateSchemaType]
):
    """Изменение с учётом удаления: удалённую запись нельзя изменить (`get_for_update` → `None`)."""

    def _select_for_update(self, id: int) -> Select[tuple[ModelType]]:
        return self.deletion.apply_mutation_guard(
            stmt=super()._select_for_update(id), model=self.model
        )


class DeleteMixin[ModelType: HasId](DeletionAwareRepository[ModelType]):
    async def delete(self, *, session: AsyncSession, id: int) -> None:
        """Удаляет запись способом из `deletion` (soft или hard).

        Raises:
            NotFound: записи нет или она уже удалена.
        """
        if not await self.deletion.delete(session=session, model=self.model, id=id):
            raise NotFound
