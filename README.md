# Library Catalog API

REST API для управления библиотечным каталогом с асинхронной работой с PostgreSQL и автоматическим обогащением данных о книгах через [Open Library API](https://openlibrary.org/developers/api).

## Стек

- **Python 3.11+**, **FastAPI**, **Pydantic v2** (`pydantic-settings`)
- **PostgreSQL 16**, **SQLAlchemy 2 (async)**, **asyncpg**, **Alembic**
- **httpx** (асинхронный клиент для Open Library с retry и таймаутами)
- **Loguru** (логирование), **Poetry**, **Docker Compose**

## Архитектура

Проект разделён на 4 слоя:

- `src/library_catalog/api/` — HTTP-роутеры (`/api/v1`), Pydantic-схемы и DI-зависимости (`Depends`)
- `src/library_catalog/domain/` — бизнес-логика (`BookService`), мапперы и доменные исключения
- `src/library_catalog/data/` — ORM-модели (`Book`) и репозитории (`BaseRepository`, `BookRepository`)
- `src/library_catalog/external/` — клиенты внешних API (`BaseApiClient`, `OpenLibraryClient`)
- `src/library_catalog/core/` — конфигурация (`.env`), подключение к БД, логирование, обработчики ошибок

## Быстрый старт

1. **Установить зависимости:**
   ```bash
   poetry install

2. Настройка переменных окружения
cp .env.example .env

3. Запуск PostgreSQL в Docker
docker compose up -d

4. Применение миграций
poetry run alembic upgrade head

5. Запуск приложения
poetry run uvicorn library_catalog.main:app --reload

## Тестирование

poetry run pytest -v