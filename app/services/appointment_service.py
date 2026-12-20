from datetime import datetime, time, timedelta
from typing import List, Optional

from app.models.appointment import STATUS_PLANNED, Appointment
from app.models.service import Service
from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.client_repository import ClientRepository
from app.repositories.master_repository import MasterRepository
from app.repositories.service_repository import ServiceRepository
from app.schemas.appointment_schema import AppointmentCreate, AppointmentReschedule
from app.services.errors import BusinessRuleError, ConflictError, NotFoundError

# Правила салона
OPEN_TIME = time(10, 0)    # салон открывается в 10:00
CLOSE_TIME = time(21, 0)   # последняя услуга заканчивается не позже 21:00
SLOT_MINUTES = 15          # запись начинается каждые 15 минут: 10:00, 10:15, ...


class AppointmentService:
    """Бизнес-логика онлайн-записи.

    Правила:
    - клиент, мастер и услуга должны существовать (404);
    - нельзя записаться на прошедшее время (400);
    - время начала кратно 15 минутам, услуга целиком в рабочих часах 10:00–21:00 (400);
    - у мастера не должно быть другой записи на это время (409);
    - переносить и отменять можно только запланированную запись и только до её начала (400).
    Одна операция = одна транзакция: commit делает сервис, а не репозиторий.
    """

    def __init__(self, appointments: AppointmentRepository, clients: ClientRepository,
                 masters: MasterRepository, services: ServiceRepository) -> None:
        self.appointments = appointments
        self.clients = clients
        self.masters = masters
        self.services = services
        self.session = appointments.session

    # --- чтение ---
    def list_appointments(self, client_id: Optional[int] = None, master_id: Optional[int] = None,
                          status: Optional[str] = None) -> List[Appointment]:
        return self.appointments.find(client_id=client_id, master_id=master_id, status=status)

    def list_client_appointments(self, client_id: int) -> List[Appointment]:
        if self.clients.get_by_id(client_id) is None:
            raise NotFoundError(f"Клиент с id={client_id} не найден")
        return self.appointments.get_by_client(client_id)

    def get_appointment(self, appointment_id: int) -> Appointment:
        appointment = self.appointments.get_by_id(appointment_id)
        if appointment is None:
            raise NotFoundError(f"Запись с id={appointment_id} не найдена")
        return appointment

    # --- правила ---
    @staticmethod
    def _check_time(start_time: datetime, service: Service) -> None:
        if start_time <= datetime.now():
            raise BusinessRuleError("Нельзя записаться на прошедшее время")
        if start_time.minute % SLOT_MINUTES or start_time.second or start_time.microsecond:
            raise BusinessRuleError(f"Запись начинается каждые {SLOT_MINUTES} минут, например 11:00 или 11:15")
        end_time = start_time + timedelta(minutes=service.duration_min)
        if start_time.time() < OPEN_TIME or end_time.date() != start_time.date() \
                or end_time.time() > CLOSE_TIME:
            raise BusinessRuleError(
                f"Услуга «{service.title}» ({service.duration_min} мин.) должна пройти "
                f"с {OPEN_TIME:%H:%M} до {CLOSE_TIME:%H:%M}")

    def _check_master_free(self, master_id: int, start_time: datetime, service: Service,
                           exclude_id: Optional[int] = None) -> None:
        if not self.appointments.is_master_free(master_id, start_time, service, exclude_id):
            raise ConflictError(f"Мастер занят в {start_time:%d.%m.%Y %H:%M}, выберите другое время")

    @staticmethod
    def _check_planned(appointment: Appointment) -> None:
        if appointment.status != STATUS_PLANNED:
            raise BusinessRuleError(f"Запись уже {appointment.status}, изменить её нельзя")
        if appointment.start_time <= datetime.now():
            raise BusinessRuleError("Запись уже началась или прошла, изменить её нельзя")

    # --- изменения ---
    def create_appointment(self, data: AppointmentCreate) -> Appointment:
        if self.clients.get_by_id(data.client_id) is None:
            raise NotFoundError(f"Клиент с id={data.client_id} не найден")
        if self.masters.get_by_id(data.master_id) is None:
            raise NotFoundError(f"Мастер с id={data.master_id} не найден")
        service = self.services.get_by_id(data.service_id)
        if service is None:
            raise NotFoundError(f"Услуга с id={data.service_id} не найдена")

        self._check_time(data.start_time, service)
        self._check_master_free(data.master_id, data.start_time, service)

        appointment = self.appointments.add(Appointment(**data.model_dump(), status=STATUS_PLANNED))
        self.session.commit()
        self.session.refresh(appointment)
        return appointment

    def reschedule(self, appointment_id: int, data: AppointmentReschedule) -> Appointment:
        appointment = self.get_appointment(appointment_id)
        self._check_planned(appointment)
        self._check_time(data.start_time, appointment.service)
        self._check_master_free(appointment.master_id, data.start_time, appointment.service,
                                exclude_id=appointment_id)
        appointment.start_time = data.start_time
        self.session.commit()
        return appointment

    def cancel(self, appointment_id: int) -> Appointment:
        appointment = self.get_appointment(appointment_id)
        self._check_planned(appointment)
        self.appointments.cancel(appointment_id)
        self.session.commit()
        return appointment

    def delete_appointment(self, appointment_id: int) -> None:
        self.get_appointment(appointment_id)
        self.appointments.delete(appointment_id)
        self.session.commit()
