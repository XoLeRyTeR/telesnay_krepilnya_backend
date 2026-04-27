# repositories/base.py
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List

T = TypeVar("T")


class IRepository(ABC, Generic[T]):

    @abstractmethod
    async def get_list(self) -> List[T]:
        pass


    @abstractmethod
    async def get_item(self, id: int) -> T | None:
        pass


    @abstractmethod
    async def create(self, item: T) -> None:
        pass


    @abstractmethod
    async def delete(self, id: int) -> None:
        pass