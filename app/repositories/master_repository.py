from app.models.master import Master
from app.repositories.base_repository import BaseRepository


class MasterRepository(BaseRepository[Master]):
    """Репозиторий мастеров салона."""

    model = Master
    order_by = "full_name"
