import pytest
from pydantic import ValidationError

from library_catalog.api.v1.schemas.book import BookCreate, BookUpdate


@pytest.mark.parametrize("isbn", ["978-0132350884", "013235088X", "013235088x"])
def test_book_create_valid_isbn(isbn: str) -> None:
    book = BookCreate(
        title="Clean Code",
        author="Robert Martin",
        year=2008,
        genre="Programming",
        pages=464,
        isbn=isbn,
    )
    assert book.isbn == isbn


@pytest.mark.parametrize("isbn", ["XXXXXXXXXX", "12X4567890", "12345", "abcdefghij"])
def test_book_create_invalid_isbn(isbn: str) -> None:
    with pytest.raises(ValidationError):
        BookCreate(
            title="Clean Code",
            author="Robert Martin",
            year=2008,
            genre="Programming",
            pages=464,
            isbn=isbn,
        )


def test_book_update_validates_isbn() -> None:
    with pytest.raises(ValidationError):
        BookUpdate(isbn="invalid-isbn")