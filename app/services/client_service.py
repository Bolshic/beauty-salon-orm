from datetime import datetime
from typing import List, Optional

from sqlalchemy.exc import IntegrityError

from app.models.client import Client
from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.client_repository import ClientRepository
from app.schemas.client_schema import ClientCreate, ClientPatch, ClientUpdate
from app.services.errors import ConflictError, NotFoundError


class ClientService:
    """Бизнес-логика работы с клиентами.

    Правила: телефон клиента уникален; клиента с предстоящими записями
    удалить нельзя, сначала записи нужно отменить.
    """

    def __init__(self, clients: ClientRepository, appointments: AppointmentRepository) -> None:
        self.clients = clients
        self.appointments = appointments
        self.session = clients.session

    def list_clients(self, search: Optional[str] = None) -> List[Client]:
        if search:
            return self.clients.search_by_name(search)
        return self.clients.get_all()

    def get_client(self, client_id: int) -> Client:
        client = self.clients.get_by_id(client_id)
        if client is None:
            raise NotFoundError(f"Клиент с id={client_id} не найден")
        return client

    def _check_phone_free(self, phone: str, client_id: Optional[int] = None) -> None:
        other = self.clients.get_by_phone(phone)
        if other is not None and other.id != client_id:
            raise ConflictError(f"Телефон {phone} уже есть у клиента {other.full_name}")

    def _commit(self, phone: Optional[str]) -> None:
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise ConflictError(f"Телефон {phone} уже занят")

    def create_client(self, data: ClientCreate) -> Client:
        self._check_phone_free(data.phone)
        client = self.clients.add(Client(**data.model_dump()))
        self._commit(data.phone)
        self.session.refresh(client)
        return client

    def update_client(self, client_id: int, data: ClientUpdate) -> Client:
        self.get_client(client_id)
        self._check_phone_free(data.phone, client_id)
        client = self.clients.update(client_id, **data.model_dump())
        self._commit(data.phone)
        return client

    def patch_client(self, client_id: int, data: ClientPatch) -> Client:
        self.get_client(client_id)
        fields = data.model_dump(exclude_unset=True, exclude_none=True)
        if fields.get("phone"):
            self._check_phone_free(fields["phone"], client_id)
        client = self.clients.update(client_id, **fields)
        self._commit(fields.get("phone"))
        return client

    def delete_client(self, client_id: int) -> None:
        client = self.get_client(client_id)
        planned = self.appointments.count(client_id=client_id, planned_from=datetime.now())
        if planned:
            raise ConflictError(
                f"У клиента {client.full_name} есть предстоящие записи ({planned}), сначала отмените их")
        self.clients.delete(client_id)  # прошлые и отменённые записи удалятся каскадно
        self.session.commit()
