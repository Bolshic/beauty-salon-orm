from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.client_schema import ClientShort
from app.schemas.master_schema import MasterShort
from app.schemas.service_schema import ServiceResponse

Source = Literal["онлайн", "по телефону", "в салоне"]


class AppointmentCreate(BaseModel):
    """Новая запись (POST /appointments/).

    Pydantic проверяет только формат. Существуют ли клиент, мастер и услуга,
    свободен ли мастер и попадает ли время в рабочие часы, проверяет сервис.
    """
    client_id: int = Field(gt=0)
    master_id: int = Field(gt=0)
    service_id: int = Field(gt=0)
    start_time: datetime = Field(examples=["2026-12-25T11:00:00"])
    source: Source = "онлайн"


class AppointmentReschedule(BaseModel):
    """Перенос записи на другое время (PATCH /appointments/{id})."""
    start_time: datetime = Field(examples=["2026-12-25T15:00:00"])


class AppointmentResponse(BaseModel):
    """Запись в ответе API: вместе с клиентом, мастером, услугой и временем окончания."""
    id: int
    start_time: datetime
    end_time: datetime
    status: str
    source: str
    client: ClientShort
    master: MasterShort
    service: ServiceResponse

    model_config = ConfigDict(from_attributes=True)
