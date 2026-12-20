from typing import List, Optional

from sqlalchemy.exc import IntegrityError

from app.models.service import Service
from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.service_repository import ServiceRepository
from app.schemas.service_schema import ServiceCreate, ServicePatch, ServiceUpdate
from app.services.errors import ConflictError, NotFoundError


class PriceListService:
    """Бизнес-логика прайс-листа: услуги салона.

    Класс назван PriceListService, чтобы не путать модель Service (услуга)
    со слоем сервисов. Правила: название услуги уникально; услугу, на которую
    есть записи, удалить нельзя.
    """

    def __init__(self, services: ServiceRepository, appointments: AppointmentRepository) -> None:
        self.services = services
        self.appointments = appointments
        self.session = services.session

    def list_services(self) -> List[Service]:
        return self.services.get_all()

    def get_service(self, service_id: int) -> Service:
        service = self.services.get_by_id(service_id)
        if service is None:
            raise NotFoundError(f"Услуга с id={service_id} не найдена")
        return service

    def _check_title_free(self, title: str, service_id: Optional[int] = None) -> None:
        other = self.services.get_by_title(title)
        if other is not None and other.id != service_id:
            raise ConflictError(f"Услуга «{title}» уже есть в прайс-листе")

    def _commit(self, title: Optional[str]) -> None:
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise ConflictError(f"Услуга «{title}» уже есть в прайс-листе")

    def create_service(self, data: ServiceCreate) -> Service:
        self._check_title_free(data.title)
        service = self.services.add(Service(**data.model_dump()))
        self._commit(data.title)
        self.session.refresh(service)
        return service

    def update_service(self, service_id: int, data: ServiceUpdate) -> Service:
        self.get_service(service_id)
        self._check_title_free(data.title, service_id)
        service = self.services.update(service_id, **data.model_dump())
        self._commit(data.title)
        return service

    def patch_service(self, service_id: int, data: ServicePatch) -> Service:
        self.get_service(service_id)
        fields = data.model_dump(exclude_unset=True, exclude_none=True)
        if fields.get("title"):
            self._check_title_free(fields["title"], service_id)
        service = self.services.update(service_id, **fields)
        self._commit(fields.get("title"))
        return service

    def delete_service(self, service_id: int) -> None:
        service = self.get_service(service_id)
        if self.appointments.count(service_id=service_id):
            raise ConflictError(f"На услугу «{service.title}» есть записи, удалить её нельзя")
        self.services.delete(service_id)
        self.session.commit()
