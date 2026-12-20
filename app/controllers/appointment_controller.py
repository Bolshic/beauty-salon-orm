from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_appointment_service
from app.schemas.appointment_schema import (AppointmentCreate, AppointmentReschedule,
                                            AppointmentResponse)
from app.services.appointment_service import AppointmentService

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.get("/", response_model=List[AppointmentResponse], summary="Список записей")
def list_appointments(
    client_id: Optional[int] = Query(default=None, description="Только записи клиента"),
    master_id: Optional[int] = Query(default=None, description="Только записи мастера"),
    status_: Optional[str] = Query(default=None, alias="status",
                                   description="запланирована или отменена"),
    service: AppointmentService = Depends(get_appointment_service),
):
    return service.list_appointments(client_id, master_id, status_)


@router.get("/{appointment_id}", response_model=AppointmentResponse, summary="Запись по id")
def get_appointment(appointment_id: int,
                    service: AppointmentService = Depends(get_appointment_service)):
    return service.get_appointment(appointment_id)


@router.post("/", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED,
             summary="Записать клиента")
def create_appointment(payload: AppointmentCreate,
                       service: AppointmentService = Depends(get_appointment_service)):
    """404, если нет клиента, мастера или услуги; 400 при нарушении правил времени;
    409, если мастер занят."""
    return service.create_appointment(payload)


@router.patch("/{appointment_id}", response_model=AppointmentResponse,
              summary="Перенести запись на другое время")
def reschedule_appointment(appointment_id: int, payload: AppointmentReschedule,
                           service: AppointmentService = Depends(get_appointment_service)):
    return service.reschedule(appointment_id, payload)


@router.post("/{appointment_id}/cancel", response_model=AppointmentResponse,
             summary="Отменить запись")
def cancel_appointment(appointment_id: int,
                       service: AppointmentService = Depends(get_appointment_service)):
    return service.cancel(appointment_id)


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Удалить запись")
def delete_appointment(appointment_id: int,
                       service: AppointmentService = Depends(get_appointment_service)) -> None:
    service.delete_appointment(appointment_id)
