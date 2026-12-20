"""Точка входа: uvicorn app.main:app --reload

Здесь собирается приложение: контроллеры и обработчики доменных ошибок.
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.controllers import (appointment_controller, client_controller, master_controller,
                             service_controller)
from app.services.errors import BusinessRuleError, ConflictError, NotFoundError

app = FastAPI(
    title="Салон красоты: онлайн-запись",
    description="REST API для клиентов, мастеров, услуг и записей салона красоты.",
    version="1.0.0",
)

app.include_router(client_controller.router)
app.include_router(master_controller.router)
app.include_router(service_controller.router)
app.include_router(appointment_controller.router)

# Доменная ошибка -> HTTP-код. Сервисы про HTTP не знают, соответствие задано только здесь.
ERROR_STATUS = {
    NotFoundError: 404,
    ConflictError: 409,
    BusinessRuleError: 400,
}


def _make_handler(status_code: int):
    async def handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status_code, content={"detail": exc.message})
    return handler


for error_class, code in ERROR_STATUS.items():
    app.add_exception_handler(error_class, _make_handler(code))


@app.get("/", tags=["info"], summary="Проверка, что сервис работает")
def root():
    return {"service": "Салон красоты: онлайн-запись", "docs": "/docs"}
