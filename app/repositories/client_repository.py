from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.client import Client
from app.repositories.base_repository import BaseRepository


class ClientRepository(BaseRepository[Client]):
    """Репозиторий для работы с клиентами салона.

    add, get_by_id, get_all, update и delete наследуются от BaseRepository.
    commit() здесь не вызывается, транзакцией управляет сервис.
    """

    model = Client
    order_by = "full_name"

    def get_by_phone(self, phone: str) -> Optional[Client]:
        stmt = select(Client).where(Client.phone == phone)
        return self.session.scalars(stmt).one_or_none()

    def search_by_name(self, text: str) -> List[Client]:
        stmt = select(Client).where(Client.full_name.contains(text)).order_by(Client.full_name)
        return list(self.session.scalars(stmt))

    def get_with_appointments(self, client_id: int) -> Optional[Client]:
        # записи клиента подгружаются сразу, без лишних запросов (N+1)
        stmt = (
            select(Client)
            .where(Client.id == client_id)
            .options(selectinload(Client.appointments))
        )
        return self.session.scalars(stmt).one_or_none()
