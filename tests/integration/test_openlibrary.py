from library_catalog.external.openlibrary.client import OpenLibraryClient


async def test_search_by_isbn() -> None:
    client = OpenLibraryClient()
    try:
        data = await client.search_by_isbn("9780132350884")
        assert isinstance(data, dict)
        assert "cover_url" in data
    finally:
        await client.close()


async def test_search_by_title_author() -> None:
    client = OpenLibraryClient()
    try:
        data = await client.search_by_title_author("Clean Code", "Robert Martin")
        assert isinstance(data, dict)
        assert "cover_url" in data
    finally:
        await client.close()