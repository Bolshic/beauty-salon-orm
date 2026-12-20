from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_appointment_service, get_client_service
from app.schemas.appointment_schema import AppointmentResponse
from app.schemas.client_schema import ClientCreate, ClientPatch, ClientResponse, ClientUpdate
from app.services.appointment_service import AppointmentService
from app.services.client_service import ClientService

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("/", response_model=List[ClientResponse], summary="Список клиентов")
def list_clients(
    search: Optional[str] = Query(default=None, description="Часть ФИО для поиска"),
    service: ClientService = Depends(get_client_service),
):
    return service.list_clients(search)


@router.get("/{client_id}", response_model=ClientResponse, summary="Клиент по id")
def get_client(client_id: int, service: ClientService = Depends(get_client_service)):
    return service.get_client(client_id)


@router.get("/{client_id}/appointments", response_model=List[AppointmentResponse],
            summary="Записи клиента")
def get_client_appointments(client_id: int,
                            service: AppointmentService = Depends(get_appointment_service)):
    return service.list_client_appointments(client_id)


@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED,
             summary="Добавить клиента")
def create_client(payload: ClientCreate, service: ClientService = Depends(get_client_service)):
    """409, если клиент с таким телефоном уже есть."""
    return service.create_client(payload)


@router.put("/{client_id}", response_model=ClientResponse, summary="Полностью обновить клиента")
def update_client(client_id: int, payload: ClientUpdate,
                  service: ClientService = Depends(get_client_service)):
    return service.update_client(client_id, payload)


@router.patch("/{client_id}", response_model=ClientResponse, summary="Частично обновить клиента")
def patch_client(client_id: int, payload: ClientPatch,
                 service: ClientService = Depends(get_client_service)):
    return service.patch_client(client_id, payload)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить клиента")
def delete_client(client_id: int, service: ClientService = Depends(get_client_service)) -> None:
    """409, если у клиента есть предстоящие записи."""
    service.delete_client(client_id)
