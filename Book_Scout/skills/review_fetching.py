from __future__ import annotations
from schemas.book import Book
from connectors.tavily import search_tavily


def fetch_reviews(book: Book) -> str:
    query = f'"{book.title}" {book.author} review readers'
    try:
        results = search_tavily(query, max_results=5)
    except Exception:
        return ""

    snippets = []
    for r in results:
        if r.get("description"):
            snippets.append(f"[{r['title']}] {r['description']}")

    return "\n\n".join(snippets)
