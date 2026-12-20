from datetime import date
from typing import List

from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_master_service
from app.schemas.appointment_schema import AppointmentResponse
from app.schemas.master_schema import MasterCreate, MasterPatch, MasterResponse, MasterUpdate
from app.services.master_service import MasterService

router = APIRouter(prefix="/masters", tags=["masters"])


@router.get("/", response_model=List[MasterResponse], summary="Список мастеров")
def list_masters(service: MasterService = Depends(get_master_service)):
    return service.list_masters()


@router.get("/{master_id}", response_model=MasterResponse, summary="Мастер по id")
def get_master(master_id: int, service: MasterService = Depends(get_master_service)):
    return service.get_master(master_id)


@router.get("/{master_id}/schedule", response_model=List[AppointmentResponse],
            summary="Расписание мастера на день")
def get_schedule(
    master_id: int,
    day: date = Query(description="День в формате ГГГГ-ММ-ДД"),
    service: MasterService = Depends(get_master_service),
):
    return service.get_schedule(master_id, day)


@router.post("/", response_model=MasterResponse, status_code=status.HTTP_201_CREATED,
             summary="Добавить мастера")
def create_master(payload: MasterCreate, service: MasterService = Depends(get_master_service)):
    return service.create_master(payload)


@router.put("/{master_id}", response_model=MasterResponse, summary="Полностью обновить мастера")
def update_master(master_id: int, payload: MasterUpdate,
                  service: MasterService = Depends(get_master_service)):
    return service.update_master(master_id, payload)


@router.patch("/{master_id}", response_model=MasterResponse, summary="Частично обновить мастера")
def patch_master(master_id: int, payload: MasterPatch,
                 service: MasterService = Depends(get_master_service)):
    return service.patch_master(master_id, payload)


@router.delete("/{master_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить мастера")
def delete_master(master_id: int, service: MasterService = Depends(get_master_service)) -> None:
    """409, если у мастера есть записи."""
    service.delete_master(master_id)
