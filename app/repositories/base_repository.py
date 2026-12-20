from typing import Generic, List, Optional, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Общие CRUD-операции для всех репозиториев.

    commit() здесь не вызывается: транзакцией управляет сервис
    (одна бизнес-операция = одна транзакция).
    """

    model: Type[ModelT]
    order_by: Optional[str] = None  # имя колонки для сортировки в get_all

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, obj: ModelT) -> ModelT:
        self.session.add(obj)
        self.session.flush()  # чтобы сразу получить id
        return obj

    def get_by_id(self, obj_id: int) -> Optional[ModelT]:
        return self.session.get(self.model, obj_id)

    def get_all(self) -> List[ModelT]:
        stmt = select(self.model)
        if self.order_by is not None:
            stmt = stmt.order_by(getattr(self.model, self.order_by))
        return list(self.session.scalars(stmt))

    def update(self, obj_id: int, **fields) -> Optional[ModelT]:
        obj = self.get_by_id(obj_id)
        if obj is None:
            return None
        for name, value in fields.items():
            setattr(obj, name, value)
        return obj

    def delete(self, obj_id: int) -> bool:
        obj = self.get_by_id(obj_id)
        if obj is None:
            return False
        self.session.delete(obj)
        return True
