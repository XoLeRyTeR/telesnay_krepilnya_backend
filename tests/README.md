# Integration tests (pytest) for this project

Этот проект на `FastAPI`, поэтому Lab 7 из ASP.NET адаптирована под `pytest + httpx + SQLAlchemy`.

## Что покрыто

- `tests/platform/test_platform_integration.py`
  - `/health` -> `200`
  - защищенный endpoint без токена -> `401`
- `tests/auth/test_auth_integration.py`
  - register success
  - login wrong password -> `401`
  - `/auth/me` без токена -> `401`
  - `/auth/me` с токеном -> текущий пользователь
- `tests/users/test_users_integration.py`
  - `/user/all` запрещен не-admin (`403`)
  - `/user/all` для admin возвращает только клиентов
  - update missing user -> `404`
  - update duplicate email -> `409`
- `tests/tariffs/test_tariffs_integration.py`
  - `/tariffs` без токена -> `401`
  - update tariffs не-admin -> `403`
  - update tariffs admin -> `200`

## Инфраструктура

- `tests/conftest.py`
  - тестовые `env` (`APP_ENV=test`, `JWT_SECRET`, `DATABASE_URL`)
  - изоляция: `drop_all/create_all` перед каждым тестом
  - `api_client` и `db_session` фикстуры
- `tests/infrastructure/test_data_seeder.py`
  - небольшие сиды пользователей по ролям: `admin/client/trainer`
- `tests/infrastructure/test_auth_helper.py`
  - получение JWT через реальный `/auth/login`

## Запуск

```bash
pytest -q
```

