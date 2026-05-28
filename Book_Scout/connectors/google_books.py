from __future__ import annotations
import os
import httpx
from schemas.book import Book


_BASE_URL = "https://www.googleapis.com/books/v1/volumes"


def search_google_books(query: str, max_results: int = 10) -> list[Book]:
    api_key = os.environ.get("GOOGLE_BOOKS_API_KEY", "")
    params = {
        "q": query,
        "maxResults": max_results,
        "printType": "books",
        "langRestrict": "en",
    }
    if api_key:
        params["key"] = api_key

    response = httpx.get(_BASE_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    books = []
    for item in data.get("items", []):
        info = item.get("volumeInfo", {})
        sale = item.get("saleInfo", {})
        books.append(Book(
            title=info.get("title", "Unknown Title"),
            author=", ".join(info.get("authors", ["Unknown Author"])),
            description=info.get("description", ""),
            published_date=info.get("publishedDate", ""),
            categories=info.get("categories", []),
            google_books_id=item.get("id", ""),
            thumbnail_url=info.get("imageLinks", {}).get("thumbnail", ""),
            page_count=info.get("pageCount", 0),
            price=_parse_price(sale),
            buy_link=sale.get("buyLink", ""),
        ))
    return books


def _parse_price(sale_info: dict) -> str:
    if sale_info.get("saleability") != "FOR_SALE":
        return ""
    retail = sale_info.get("retailPrice") or sale_info.get("listPrice")
    if not retail:
        return ""
    amount = retail.get("amount", "")
    currency = retail.get("currencyCode", "")
    if not amount:
        return ""
    return f"{currency} {amount:.2f}" if isinstance(amount, float) else f"{currency} {amount}"


def lookup_book(title: str, author: str) -> Book | None:
    query = f'intitle:"{title}" inauthor:"{author}"'
    results = search_google_books(query, max_results=3)
    if results:
        return results[0]
    # Fallback: title only
    results = search_google_books(f'intitle:"{title}"', max_results=3)
    return results[0] if results else None
