from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ServiceBase(BaseModel):
    """Поля услуги салона.

    Название уникально (String(100), проверяет сервис). Цена в рублях больше нуля.
    Длительность кратна 15 минутам: сетка записи в салоне по 15 минут, не больше 8 часов.
    """
    title: str = Field(min_length=2, max_length=100, examples=["Стрижка женская"])
    price: int = Field(gt=0, le=100000, examples=[1500])
    duration_min: int = Field(ge=15, le=480, multiple_of=15, examples=[60])


class ServiceCreate(ServiceBase):
    """Новая услуга (POST /services/)."""


class ServiceUpdate(ServiceBase):
    """Полное обновление (PUT /services/{id})."""


class ServicePatch(BaseModel):
    """Частичное обновление (PATCH /services/{id}), например только цена."""
    title: Optional[str] = Field(default=None, min_length=2, max_length=100)
    price: Optional[int] = Field(default=None, gt=0, le=100000)
    duration_min: Optional[int] = Field(default=None, ge=15, le=480, multiple_of=15)


class ServiceResponse(ServiceBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
