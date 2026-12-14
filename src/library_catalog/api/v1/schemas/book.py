from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, BaseModel, Field


def validate_isbn_format(v: str | None) -> str | None:
    """Валидация формата ISBN-10 / ISBN-13."""
    if v is None:
        return v

    clean = v.replace("-", "").replace(" ", "").upper()

    if len(clean) == 10:
        if not (clean[:9].isdigit() and (clean[9].isdigit() or clean[9] == "X")):
            raise ValueError("ISBN-10 must be 9 digits followed by a digit or 'X'")
    elif len(clean) == 13:
        if not clean.isdigit():
            raise ValueError("ISBN-13 must contain only digits")
    else:
        raise ValueError("ISBN must be 10 or 13 characters (excluding hyphens and spaces)")

    return v


IsbnStr = Annotated[
    str | None,
    Field(None, min_length=10, max_length=20),
    AfterValidator(validate_isbn_format),
]


class BookBase(BaseModel):
    """Базовая схема с общими полями"""

    title: str = Field(..., min_length=1, max_length=500)
    author: str = Field(..., min_length=1, max_length=500)
    year: int = Field(..., ge=1000, le=2100)
    genre: str = Field(..., min_length=1, max_length=500)
    pages: int = Field(..., gt=0)


class BookCreate(BookBase):
    """Схема создания книги."""

    isbn: IsbnStr = None
    description: str | None = Field(None, max_length=5000)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Clean Code",
                    "author": "Robert Martin",
                    "year": 2008,
                    "genre": "Programming",
                    "pages": 464,
                    "isbn": "978-0132350884",
                    "description": "A Handbook of Agile Software Craftsmanship",
                }
            ]
        }
    }


class BookUpdate(BaseModel):
    """Схема для обновления книги (все поля опциональны)."""

    title: str | None = Field(None, min_length=1, max_length=500)
    author: str | None = Field(None, min_length=1, max_length=300)
    year: int | None = Field(None, ge=1000, le=2100)
    genre: str | None = Field(None, min_length=1, max_length=100)
    pages: int | None = Field(None, gt=0)
    available: bool | None = None
    isbn: IsbnStr = None
    description: str | None = Field(None, max_length=5000)


class ShowBook(BookBase):
    """Схема для отображения книги (response)."""

    book_id: UUID
    available: bool
    isbn: str | None
    description: str | None
    extra: dict | None
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,  # Для ORM моделей
        "json_schema_extra": {
            "examples": [
                {
                    "book_id": "123e4567-e89b-12d3-a456-426614174000",
                    "title": "Clean Code",
                    "author": "Robert Martin",
                    "year": 2008,
                    "genre": "Programming",
                    "pages": 464,
                    "available": True,
                    "isbn": "978-0132350884",
                    "description": "A Handbook of Agile Software Craftsmanship",
                    "extra": {
                        "cover_url": "https://covers.openlibrary.org/b/id/123-L.jpg",
                        "subjects": ["Computer Science", "Software Engineering"],
                    },
                    "created_at": "2024-01-01T12:00:00",
                    "updated_at": "2024-01-01T12:00:00",
                }
            ]
        },
    }


class BookFilters(BaseModel):
    """Фильтры для поиска книг."""

    title: str | None = Field(None, description="Поиск по названию (частичное совпадение)")
    author: str | None = Field(None, description="Поиск по автору (частичное совпадение)")
    genre: str | None = Field(None, description="Частичное совпадение жанра")
    year: int | None = Field(None, description="Точное совпадение года")
    available: bool | None = Field(None, description="Фильтр по доступности")
