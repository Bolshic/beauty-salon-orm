from datetime import date, datetime, time, timedelta
from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from app.models.appointment import STATUS_CANCELLED, STATUS_PLANNED, Appointment
from app.models.service import Service
from app.repositories.base_repository import BaseRepository


class AppointmentRepository(BaseRepository[Appointment]):
    """Репозиторий записей клиентов (основа онлайн-записи).

    add, get_by_id, get_all и delete наследуются от BaseRepository.
    """

    model = Appointment
    order_by = "start_time"

    def _with_details(self, stmt):
        # клиент, мастер и услуга нужны в каждом ответе API, грузим их сразу (без N+1)
        return stmt.options(
            joinedload(Appointment.client),
            joinedload(Appointment.master),
            joinedload(Appointment.service),
        )

    def find(self, client_id: Optional[int] = None, master_id: Optional[int] = None,
             status: Optional[str] = None) -> List[Appointment]:
        stmt = select(Appointment)
        if client_id is not None:
            stmt = stmt.where(Appointment.client_id == client_id)
        if master_id is not None:
            stmt = stmt.where(Appointment.master_id == master_id)
        if status is not None:
            stmt = stmt.where(Appointment.status == status)
        stmt = self._with_details(stmt).order_by(Appointment.start_time)
        return list(self.session.scalars(stmt))

    def get_by_client(self, client_id: int) -> List[Appointment]:
        return self.find(client_id=client_id)

    def get_by_master_on_day(self, master_id: int, day: date) -> List[Appointment]:
        # расписание мастера на день, вместе с услугой и клиентом
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)
        stmt = select(Appointment).where(
            Appointment.master_id == master_id,
            Appointment.start_time >= start,
            Appointment.start_time < end,
            Appointment.status != STATUS_CANCELLED,
        )
        stmt = self._with_details(stmt).order_by(Appointment.start_time)
        return list(self.session.scalars(stmt))

    def is_master_free(self, master_id: int, start_time: datetime, service: Service,
                       exclude_id: Optional[int] = None) -> bool:
        """Свободен ли мастер на время услуги (записи не должны пересекаться).

        exclude_id: запись, которую переносят, саму с собой не сравниваем.
        """
        end_time = start_time + timedelta(minutes=service.duration_min)
        for a in self.get_by_master_on_day(master_id, start_time.date()):
            if a.id == exclude_id:
                continue
            if a.start_time < end_time and start_time < a.end_time:
                return False
        return True

    def count(self, client_id: Optional[int] = None, master_id: Optional[int] = None,
              service_id: Optional[int] = None, planned_from: Optional[datetime] = None) -> int:
        """Сколько записей у клиента, мастера или на услугу.

        planned_from: считать только запланированные записи, начиная с этого времени.
        """
        stmt = select(func.count()).select_from(Appointment)
        if client_id is not None:
            stmt = stmt.where(Appointment.client_id == client_id)
        if master_id is not None:
            stmt = stmt.where(Appointment.master_id == master_id)
        if service_id is not None:
            stmt = stmt.where(Appointment.service_id == service_id)
        if planned_from is not None:
            stmt = stmt.where(Appointment.status == STATUS_PLANNED,
                              Appointment.start_time >= planned_from)
        return self.session.scalar(stmt)

    def cancel(self, appointment_id: int) -> bool:
        appointment = self.get_by_id(appointment_id)
        if appointment is None:
            return False
        appointment.status = STATUS_CANCELLED
        return True
