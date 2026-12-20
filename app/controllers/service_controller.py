from typing import List

from fastapi import APIRouter, Depends, status

from app.dependencies import get_price_list_service
from app.schemas.service_schema import ServiceCreate, ServicePatch, ServiceResponse, ServiceUpdate
from app.services.price_list_service import PriceListService

router = APIRouter(prefix="/services", tags=["services"])


@router.get("/", response_model=List[ServiceResponse], summary="Прайс-лист: все услуги")
def list_services(service: PriceListService = Depends(get_price_list_service)):
    return service.list_services()


@router.get("/{service_id}", response_model=ServiceResponse, summary="Услуга по id")
def get_service(service_id: int, service: PriceListService = Depends(get_price_list_service)):
    return service.get_service(service_id)


@router.post("/", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED,
             summary="Добавить услугу")
def create_service(payload: ServiceCreate,
                   service: PriceListService = Depends(get_price_list_service)):
    """409, если услуга с таким названием уже есть."""
    return service.create_service(payload)


@router.put("/{service_id}", response_model=ServiceResponse, summary="Полностью обновить услугу")
def update_service(service_id: int, payload: ServiceUpdate,
                   service: PriceListService = Depends(get_price_list_service)):
    return service.update_service(service_id, payload)


@router.patch("/{service_id}", response_model=ServiceResponse,
              summary="Частично обновить услугу (например, цену)")
def patch_service(service_id: int, payload: ServicePatch,
                  service: PriceListService = Depends(get_price_list_service)):
    return service.patch_service(service_id, payload)


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удалить услугу")
def delete_service(service_id: int,
                   service: PriceListService = Depends(get_price_list_service)) -> None:
    """409, если на услугу есть записи."""
    service.delete_service(service_id)
