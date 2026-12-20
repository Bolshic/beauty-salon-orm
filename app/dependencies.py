"""DI-граф: как собираются объекты приложения.

SessionLocal -> Session -> Repository -> Service -> (в Controller)
Одна сессия на запрос: FastAPI кэширует get_session, поэтому все
репозитории одного запроса работают в одной транзакции.
"""
from typing import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.repositories import (AppointmentRepository, ClientRepository, MasterRepository,
                              ServiceRepository)
from app.services.appointment_service import AppointmentService
from app.services.client_service import ClientService
from app.services.master_service import MasterService
from app.services.price_list_service import PriceListService


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_client_repository(session: Session = Depends(get_session)) -> ClientRepository:
    return ClientRepository(session)


def get_master_repository(session: Session = Depends(get_session)) -> MasterRepository:
    return MasterRepository(session)


def get_service_repository(session: Session = Depends(get_session)) -> ServiceRepository:
    return ServiceRepository(session)


def get_appointment_repository(session: Session = Depends(get_session)) -> AppointmentRepository:
    return AppointmentRepository(session)


def get_client_service(
    clients: ClientRepository = Depends(get_client_repository),
    appointments: AppointmentRepository = Depends(get_appointment_repository),
) -> ClientService:
    return ClientService(clients, appointments)


def get_master_service(
    masters: MasterRepository = Depends(get_master_repository),
    appointments: AppointmentRepository = Depends(get_appointment_repository),
) -> MasterService:
    return MasterService(masters, appointments)


def get_price_list_service(
    services: ServiceRepository = Depends(get_service_repository),
    appointments: AppointmentRepository = Depends(get_appointment_repository),
) -> PriceListService:
    return PriceListService(services, appointments)


def get_appointment_service(
    appointments: AppointmentRepository = Depends(get_appointment_repository),
    clients: ClientRepository = Depends(get_client_repository),
    masters: MasterRepository = Depends(get_master_repository),
    services: ServiceRepository = Depends(get_service_repository),
) -> AppointmentService:
    return AppointmentService(appointments, clients, masters, services)
