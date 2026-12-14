from datetime import datetime
from uuid import UUID

from loguru import logger

from ...api.v1.schemas.book import BookCreate, BookUpdate, ShowBook
from ...data.repositories.book_repository import BookRepository
from ...external.openlibrary.client import OpenLibraryClient
from ..exceptions import (
    BookAlreadyExistsException,
    BookNotFoundException,
    InvalidPagesException,
    InvalidYearException,
    OpenLibraryException,
    OpenLibraryTimeoutException,
)
from ..mappers.book_mapper import BookMapper


class BookService:
    """Сервис бизнес-логики для работы с книгами."""

    def __init__(
        self,
        book_repository: BookRepository,
        openlibrary_client: OpenLibraryClient,
    ) -> None:
        self.book_repo = book_repository
        self.ol_client = openlibrary_client

    async def create_book(self, book_data: BookCreate) -> ShowBook:
        """Создать книгу с валидацией, проверкой ISBN и обогащением данных."""
        self._validate_book_data(book_data)

        if book_data.isbn:
            existing = await self.book_repo.find_by_isbn(book_data.isbn)
            if existing:
                raise BookAlreadyExistsException(book_data.isbn)

        extra = await self._enrich_book_data(book_data)

        try:
            book = await self.book_repo.create(
                title=book_data.title,
                author=book_data.author,
                year=book_data.year,
                genre=book_data.genre,
                pages=book_data.pages,
                isbn=book_data.isbn,
                description=book_data.description,
                extra=extra,
            )
            await self.book_repo.session.commit()
            await self.book_repo.session.refresh(book)
        except Exception:
            await self.book_repo.session.rollback()
            raise

        return BookMapper.to_show_book(book)

    async def get_book(self, book_id: UUID) -> ShowBook:
        """Получить книгу по ID."""
        book = await self.book_repo.get_by_id(book_id)
        if book is None:
            raise BookNotFoundException(book_id)
        return BookMapper.to_show_book(book)

    async def update_book(
        self,
        book_id: UUID,
        book_data: BookUpdate,
    ) -> ShowBook:
        """Обновить книгу."""
        existing = await self.book_repo.get_by_id(book_id)
        if existing is None:
            raise BookNotFoundException(book_id)

        update_payload = book_data.model_dump(exclude_unset=True)
        if "year" in update_payload:
            self._validate_year(update_payload["year"])
        if "pages" in update_payload:
            self._validate_pages(update_payload["pages"])

        try:
            updated = await self.book_repo.update(book_id, **update_payload)
            if updated is None:
                raise BookNotFoundException(book_id)
            await self.book_repo.session.commit()
            await self.book_repo.session.refresh(updated)
        except Exception:
            await self.book_repo.session.rollback()
            raise

        return BookMapper.to_show_book(updated)

    async def delete_book(self, book_id: UUID) -> None:
        """Удалить книгу."""
        try:
            deleted = await self.book_repo.delete(book_id)
            if not deleted:
                raise BookNotFoundException(book_id)
            await self.book_repo.session.commit()
        except Exception:
            await self.book_repo.session.rollback()
            raise

    async def search_books(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[ShowBook], int]:
        """Поиск книг с фильтрацией и пагинацией."""
        books = await self.book_repo.find_by_filters(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
            limit=limit,
            offset=offset,
        )

        total = await self.book_repo.count_by_filters(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
        )

        return BookMapper.to_show_books(books), total

    # Приватные методы

    def _validate_book_data(self, data: BookCreate) -> None:
        """Валидация бизнес-правил для новой книги."""
        self._validate_year(data.year)
        self._validate_pages(data.pages)

    def _validate_year(self, year: int) -> None:
        """Проверить валидность года."""
        current_year = datetime.now().year
        if year < 1000 or year > current_year:
            raise InvalidYearException(year)

    def _validate_pages(self, pages: int) -> None:
        """Проверить, что количество страниц валидно."""
        if pages <= 0:
            raise InvalidPagesException(pages)

    async def _enrich_book_data(self, book_data: BookCreate) -> dict | None:
        """Обогатить данные книги из Open Library."""
        try:
            extra = await self.ol_client.enrich(
                title=book_data.title,
                author=book_data.author,
                isbn=book_data.isbn,
            )
            return extra if extra else None
        except (OpenLibraryException, OpenLibraryTimeoutException):
            logger.warning(
                "Failed to enrich data from Open Library | title={} | author={}",
                book_data.title,
                book_data.author,
            )
            return None
