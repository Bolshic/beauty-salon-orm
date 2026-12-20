from typing import Optional

from sqlalchemy import select

from app.models.service import Service
from app.repositories.base_repository import BaseRepository


class ServiceRepository(BaseRepository[Service]):
    """Репозиторий услуг салона (прайс-лист)."""

    model = Service
    order_by = "title"

    def get_by_title(self, title: str) -> Optional[Service]:
        stmt = select(Service).where(Service.title == title)
        return self.session.scalars(stmt).one_or_none()
