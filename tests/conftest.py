from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from library_catalog.api.v1.schemas.book import BookCreate
from library_catalog.data.models.book import Book
from library_catalog.domain.services.book_service import BookService


@pytest.fixture
def sample_book_create() -> BookCreate:
    return BookCreate(
        title="Clean Code",
        author="Robert Martin",
        year=2008,
        genre="Programming",
        pages=464,
        isbn="978-0132350884",
        description="A Handbook of Agile Software Craftsmanship",
    )


@pytest.fixture
def sample_book_entity(sample_book_create: BookCreate) -> Book:
    now = datetime.now(UTC)
    return Book(
        book_id=uuid4(),
        title=sample_book_create.title,
        author=sample_book_create.author,
        year=sample_book_create.year,
        genre=sample_book_create.genre,
        pages=sample_book_create.pages,
        available=True,
        isbn=sample_book_create.isbn,
        description=sample_book_create.description,
        extra={"cover_url": "https://covers.openlibrary.org/b/id/123-L.jpg"},
        created_at=now,
        updated_at=now,
    )


@pytest.fixture
def mock_book_repo() -> AsyncMock:
    repo = AsyncMock()
    repo.session = AsyncMock()
    return repo


@pytest.fixture
def mock_ol_client() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def book_service(mock_book_repo: AsyncMock, mock_ol_client: AsyncMock) -> BookService:
    return BookService(
        book_repository=mock_book_repo,
        openlibrary_client=mock_ol_client,
    )