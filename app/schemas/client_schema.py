from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.common import PHONE_EXAMPLE, PHONE_PATTERN


class ClientBase(BaseModel):
    """Поля клиента, общие для входа и выхода.

    Ограничения взяты из ORM-модели Client:
    full_name String(150), phone String(20) unique, email String(200) может быть пустым.
    Уникальность телефона проверяет сервис: Pydantic про базу не знает.
    """
    full_name: str = Field(min_length=2, max_length=150, examples=["Иванова Мария"])
    phone: str = Field(pattern=PHONE_PATTERN, examples=[PHONE_EXAMPLE])
    email: Optional[EmailStr] = Field(default=None, max_length=200)


class ClientCreate(ClientBase):
    """Новый клиент (POST /clients/)."""


class ClientUpdate(ClientBase):
    """Полное обновление (PUT /clients/{id}): присылаются все поля."""


class ClientPatch(BaseModel):
    """Частичное обновление (PATCH /clients/{id}): меняются только переданные поля."""
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    phone: Optional[str] = Field(default=None, pattern=PHONE_PATTERN)
    email: Optional[EmailStr] = Field(default=None, max_length=200)


class ClientResponse(ClientBase):
    """Клиент в ответе API, без списка записей."""
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ClientShort(BaseModel):
    """Клиент внутри записи: только то, что нужно администратору."""
    id: int
    full_name: str
    phone: str

    model_config = ConfigDict(from_attributes=True)
