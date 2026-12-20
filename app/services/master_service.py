from datetime import date
from typing import List

from app.models.appointment import Appointment
from app.models.master import Master
from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.master_repository import MasterRepository
from app.schemas.master_schema import MasterCreate, MasterPatch, MasterUpdate
from app.services.errors import ConflictError, NotFoundError


class MasterService:
    """Бизнес-логика работы с мастерами.

    Правило: мастера, у которого есть записи, удалить нельзя,
    иначе в истории записей пропадёт, кто оказывал услугу.
    """

    def __init__(self, masters: MasterRepository, appointments: AppointmentRepository) -> None:
        self.masters = masters
        self.appointments = appointments
        self.session = masters.session

    def list_masters(self) -> List[Master]:
        return self.masters.get_all()

    def get_master(self, master_id: int) -> Master:
        master = self.masters.get_by_id(master_id)
        if master is None:
            raise NotFoundError(f"Мастер с id={master_id} не найден")
        return master

    def create_master(self, data: MasterCreate) -> Master:
        master = self.masters.add(Master(**data.model_dump()))
        self.session.commit()
        self.session.refresh(master)
        return master

    def update_master(self, master_id: int, data: MasterUpdate) -> Master:
        self.get_master(master_id)
        master = self.masters.update(master_id, **data.model_dump())
        self.session.commit()
        return master

    def patch_master(self, master_id: int, data: MasterPatch) -> Master:
        self.get_master(master_id)
        master = self.masters.update(master_id, **data.model_dump(exclude_unset=True, exclude_none=True))
        self.session.commit()
        return master

    def delete_master(self, master_id: int) -> None:
        master = self.get_master(master_id)
        if self.appointments.count(master_id=master_id):
            raise ConflictError(f"У мастера {master.full_name} есть записи, удалить его нельзя")
        self.masters.delete(master_id)
        self.session.commit()

    def get_schedule(self, master_id: int, day: date) -> List[Appointment]:
        """Расписание мастера на день без отменённых записей."""
        self.get_master(master_id)
        return self.appointments.get_by_master_on_day(master_id, day)
