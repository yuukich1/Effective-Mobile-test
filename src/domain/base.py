from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class BaseSQLModels(DeclarativeBase):

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

T = TypeVar("T", bound=DeclarativeBase)


class AbstractRepository(ABC, Generic[T]):
    
    @abstractmethod
    async def get(self, id: Any) -> T:
        raise NotImplementedError

    @abstractmethod
    async def list(self, **kwargs) -> list[T]:
        raise NotImplementedError

    @abstractmethod
    async def create(self, data: dict) -> T:
        raise NotImplementedError

    @abstractmethod
    async def update(self, id: Any, data: dict) -> T:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, id: Any) -> None:
        raise NotImplementedError

class AbstractUnitOfWork(ABC):

    async def __aenter__(self) -> "AbstractUnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):

        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()

    @abstractmethod
    async def commit(self):
        raise NotImplementedError

    @abstractmethod
    async def rollback(self):
        raise NotImplementedError
    
    @abstractmethod
    async def refresh(self, instance):
        raise NotImplementedError
    