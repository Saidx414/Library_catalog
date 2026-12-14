from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from library_catalog.api.v1.schemas.book import BookCreate
from library_catalog.data.models.book import Book
from library_catalog.domain.exceptions import (
    BookAlreadyExistsException,
    BookNotFoundException,
    InvalidYearException,
    OpenLibraryTimeoutException,
)
from library_catalog.domain.services.book_service import BookService


async def test_create_book_success(
    book_service: BookService,
    mock_book_repo: AsyncMock,
    mock_ol_client: AsyncMock,
    sample_book_create: BookCreate,
    sample_book_entity: Book,
) -> None:
    mock_book_repo.find_by_isbn.return_value = None
    mock_ol_client.enrich.return_value = {"cover_url": "https://example.com/cover.jpg"}
    mock_book_repo.create.return_value = sample_book_entity

    result = await book_service.create_book(sample_book_create)

    assert result.title == sample_book_create.title
    mock_book_repo.session.commit.assert_awaited_once()


async def test_create_book_duplicate_isbn(
    book_service: BookService,
    mock_book_repo: AsyncMock,
    sample_book_create: BookCreate,
    sample_book_entity: Book,
) -> None:
    mock_book_repo.find_by_isbn.return_value = sample_book_entity

    with pytest.raises(BookAlreadyExistsException):
        await book_service.create_book(sample_book_create)


async def test_create_book_future_year(book_service: BookService) -> None:
    future_book = BookCreate(
        title="Future Book",
        author="Author",
        year=2099,
        genre="Sci-Fi",
        pages=100,
    )

    with pytest.raises(InvalidYearException):
        await book_service.create_book(future_book)


async def test_create_book_openlibrary_timeout_still_creates(
    book_service: BookService,
    mock_book_repo: AsyncMock,
    mock_ol_client: AsyncMock,
    sample_book_create: BookCreate,
    sample_book_entity: Book,
) -> None:
    mock_book_repo.find_by_isbn.return_value = None
    mock_ol_client.enrich.side_effect = OpenLibraryTimeoutException(10.0)
    mock_book_repo.create.return_value = sample_book_entity

    result = await book_service.create_book(sample_book_create)

    assert result.book_id == sample_book_entity.book_id
    mock_book_repo.create.assert_awaited_once()


async def test_get_book_not_found(
    book_service: BookService,
    mock_book_repo: AsyncMock,
) -> None:
    mock_book_repo.get_by_id.return_value = None

    with pytest.raises(BookNotFoundException):
        await book_service.get_book(uuid4())