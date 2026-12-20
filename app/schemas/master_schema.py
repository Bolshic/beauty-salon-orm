from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import PHONE_EXAMPLE, PHONE_PATTERN


class MasterBase(BaseModel):
    """Поля мастера. Ограничения из модели Master: String(150), String(100), String(20)."""
    full_name: str = Field(min_length=2, max_length=150, examples=["Смирнова Ольга"])
    specialization: str = Field(min_length=2, max_length=100, examples=["парикмахер"])
    phone: str = Field(pattern=PHONE_PATTERN, examples=[PHONE_EXAMPLE])


class MasterCreate(MasterBase):
    """Новый мастер (POST /masters/)."""


class MasterUpdate(MasterBase):
    """Полное обновление (PUT /masters/{id})."""


class MasterPatch(BaseModel):
    """Частичное обновление (PATCH /masters/{id})."""
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    specialization: Optional[str] = Field(default=None, min_length=2, max_length=100)
    phone: Optional[str] = Field(default=None, pattern=PHONE_PATTERN)


class MasterResponse(MasterBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class MasterShort(BaseModel):
    """Мастер внутри записи."""
    id: int
    full_name: str
    specialization: str

    model_config = ConfigDict(from_attributes=True)
