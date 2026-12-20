# Онлайн-запись в салон красоты

Лабораторная работа по дисциплине «Командное проектирование и разработка».
Предметная область — автоматизация онлайн-записи в салоне красоты (тема моей ВКР).

Python, SQLAlchemy (ORM), Alembic (миграции), база SQLite, FastAPI (REST API).

ЛР4: модели, подключение к базе, репозитории и миграции.
ЛР5: REST API и бизнес-логика, слои контроллеров, схем и сервисов.

## Структура проекта

```
app/
  main.py        точка входа FastAPI: роутеры и обработчики ошибок
  dependencies.py  DI-граф: сессия, репозиторий, сервис
  controllers/   эндпоинты: clients, masters, services, appointments
  schemas/       Pydantic-схемы входа и выхода
  services/      бизнес-логика и транзакции, доменные исключения
  repositories/  доступ к базе (общий BaseRepository и по сущностям)
  models/        модели: клиент, мастер, услуга, запись
  db/            подключение к базе: Base, engine, сессия
migrations/      миграции Alembic
examples/
  test_repositories.py   проверка методов репозиториев
postman/
  beauty_salon_api.postman_collection.json   запросы для Postman
```

## Схема данных

```mermaid
erDiagram
    CLIENTS ||--o{ APPOINTMENTS : "делает"
    MASTERS ||--o{ APPOINTMENTS : "принимает"
    SERVICES ||--o{ APPOINTMENTS : "на услугу"

    CLIENTS {
        int id PK
        string full_name
        string phone "уникальный"
        string email "может быть пустым"
        datetime created_at
    }
    MASTERS {
        int id PK
        string full_name
        string specialization
        string phone
    }
    SERVICES {
        int id PK
        string title "уникальное"
        int price "руб."
        int duration_min "мин."
    }
    APPOINTMENTS {
        int id PK
        int client_id FK
        int master_id FK
        int service_id FK
        datetime start_time
        string status "запланирована / отменена"
        string source "онлайн / по телефону"
    }
```

Клиент может записаться много раз, у мастера много записей, одна услуга встречается во многих записях.
Каждая запись — это один клиент, один мастер и одна услуга на определённое время.

## Репозитории

`ClientRepository` — CRUD для клиентов: добавить, найти по id и по телефону, поиск по имени,
список всех, изменить, удалить, клиент вместе с его записями.

`AppointmentRepository` — записи: создать, записи клиента, расписание мастера на день,
проверка, свободен ли мастер на время услуги, отмена, удаление.

Репозитории не вызывают `commit()`, транзакцией управляет код, который создал сессию.

## Установка

    python3 -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

## Миграции

    alembic upgrade head                              # создать / обновить базу
    alembic revision --autogenerate -m "описание"     # новая миграция после изменения моделей
    alembic downgrade -1                              # откатить последнюю

## Проверка

    python -m examples.test_repositories


## REST API (ЛР5)

Запуск сервера (база создаётся миграцией `alembic upgrade head`):

    pip install -r requirements.txt
    uvicorn app.main:app --reload

Сервис работает на http://127.0.0.1:8000, документация Swagger: http://127.0.0.1:8000/docs

| Метод | Путь | Что делает |
|---|---|---|
| GET | /clients/?search= | список клиентов, поиск по ФИО |
| GET, PUT, PATCH, DELETE | /clients/{id} | клиент |
| POST | /clients/ | добавить клиента |
| GET | /clients/{id}/appointments | записи клиента |
| GET, POST | /masters/ | мастера |
| GET, PUT, PATCH, DELETE | /masters/{id} | мастер |
| GET | /masters/{id}/schedule?day=ГГГГ-ММ-ДД | расписание мастера на день |
| GET, POST | /services/ | прайс-лист, добавить услугу |
| GET, PUT, PATCH, DELETE | /services/{id} | услуга |
| GET | /appointments/?client_id=&master_id=&status= | записи с фильтрами |
| POST | /appointments/ | записать клиента |
| GET, DELETE | /appointments/{id} | запись |
| PATCH | /appointments/{id} | перенести запись |
| POST | /appointments/{id}/cancel | отменить запись |

Слои:
- контроллер принимает HTTP-запрос, вызывает один метод сервиса и отдаёт ответ по response_model;
- схема проверяет формат данных: телефон +7 и 10 цифр, email, цена больше нуля, длительность кратна 15 минутам;
- сервис проверяет правила салона и делает commit, про HTTP не знает и бросает доменные исключения;
- `app/main.py` превращает исключения в коды: NotFoundError 404, ConflictError 409, BusinessRuleError 400.

Правила салона (бизнес-логика):
- телефон клиента и название услуги уникальны (409);
- нельзя записаться на прошедшее время, запись начинается каждые 15 минут, услуга целиком с 10:00 до 21:00 (400);
- у мастера не может быть двух записей на одно время, в том числе при переносе (409);
- переносить и отменять можно только запланированную запись до её начала (400);
- клиента с предстоящими записями, мастера и услугу с записями удалить нельзя (409).

Postman: меню File, затем Import, файл `postman/beauty_salon_api.postman_collection.json`.
Запросы идут по порядку: мастер, услуга, клиент, запись. id созданных объектов и время записи (завтра 11:00)
коллекция подставляет сама.
