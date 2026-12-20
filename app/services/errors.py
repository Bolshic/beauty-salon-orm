"""Доменные исключения сервисов.

Сервисы не знают про HTTP: они бросают эти исключения, а app/main.py
в одном месте превращает их в коды ответа 404, 409 и 400.
"""


class NotFoundError(Exception):
    """Объект с таким id не найден."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ConflictError(Exception):
    """Операция противоречит данным в базе: телефон занят, мастер занят и т.п."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class BusinessRuleError(Exception):
    """Нарушено правило салона: запись в прошлое, вне рабочих часов и т.п."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)
