# API абонементов фитнес-клуба

Backend-приложение для управления клиентами, абонементами и посещениями фитнес-клуба.

Реализовано на **FastAPI + SQLAlchemy (SQLite)**

## Запуск

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите сервер:
```bash
unvicorn main:app -- reload
```

3. Откройте Swagger UI: http://127.0.0.1:8000/docs

## Тесты

```bash
pytest
```

## Эндпоинты
| Метод | URL       | Описание |
|-------|-----------|----------|
| GET | /plans    | Список тарифов |
| POST | /clients  | Создать клиента (name, phone) |
| GET |      /clients/{id}     | Клиент и его активный абонемент |
| POST |/clients/{id}/memberships|Купить абонемент (plan_id)|
| POST |/clients/{id}/visits|Отметить посещение|
| GET |/clients/{id}/visits|История посещений (новые сверху)|

## Примеры запросов

### Создать клиента
```bash
curl -X POST http://127.0.0.1:8000/clients \
  -H "Content-Type: application/json" \
  -d '{"name": "Иван", "phone": "+79991234567"}'
```

### Купить абонемент
```bash
curl -X POST http://127.0.0.1:8000/clients/1/memberships \
  -H "Content-Type: application/json" \
  -d '{"plan_id": 2}'
```

### Отметить посещение
```bash
curl -X POST http://127.0.0.1:8000/clients/1/visits
```

### История посещений
```bash
curl http://127.0.0.1:8000/clients/1/visits
```

## Технологии
- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- Pytest

