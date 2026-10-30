from collections.abc import Sequence
from typing import Protocol

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.delete_strategy import DeletedFilter


class HasIdProtocol(Protocol):
    id: int


class Readable[ModelType: HasIdProtocol](Protocol):
    async def get(self, *, session: AsyncSession, id: int) -> ModelType | None: ...
    async def get_page(self, *, session: AsyncSession) -> Sequence[ModelType]: ...


class DeletionAwareReadable[ModelType: HasIdProtocol](Protocol):
    async def get(
        self, *, session: AsyncSession, id: int, deleted: DeletedFilter = DeletedFilter.EXCLUDE
    ) -> ModelType | None: ...
    async def get_page(
        self, *, session: AsyncSession, deleted: DeletedFilter = DeletedFilter.EXCLUDE
    ) -> Sequence[ModelType]: ...


class Creatable[ModelType: HasIdProtocol, CreateSchemaType: BaseModel](Protocol):
    async def create(self, *, session: AsyncSession, data: CreateSchemaType) -> ModelType: ...


class Updatable[ModelType: HasIdProtocol, UpdateSchemaType: BaseModel](Protocol):
    async def update(
        self, *, session: AsyncSession, id: int, data: UpdateSchemaType
    ) -> ModelType: ...


class Deletable(Protocol):
    async def delete(self, *, session: AsyncSession, id: int) -> None: ...
