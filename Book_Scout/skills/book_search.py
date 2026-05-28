from __future__ import annotations
import anthropic
from schemas.book import Book
from schemas.intent import Intent
from connectors.google_books import search_google_books

_client = anthropic.Anthropic()

_SYSTEM = """\
You are the search query generator for Book Scout.

Given a topic and context, generate 2–3 precise Google Books search queries that will surface the most relevant books.
Vary the queries: one broad, one specific, one that targets a particular angle or format (e.g. "popular science", "academic", "narrative").
Return only the queries — no explanations.\
"""


def search_books(topic: str, intent: Intent, max_per_query: int = 6) -> list[Book]:
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=256,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        tools=[{
            "name": "generate_queries",
            "description": "Generate search queries for Google Books.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "queries": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "2–3 search queries."
                    }
                },
                "required": ["queries"],
            },
        }],
        tool_choice={"type": "tool", "name": "generate_queries"},
        messages=[{
            "role": "user",
            "content": f"Topic: {topic}\nUser context: {intent.user_context}\nRigor preference: {intent.rigor_preference}"
        }],
    )

    queries = response.content[0].input["queries"]

    seen_ids: set[str] = set()
    books: list[Book] = []
    for query in queries:
        for book in search_google_books(query, max_results=max_per_query):
            key = book.google_books_id or f"{book.title}::{book.author}"
            if key not in seen_ids and book.description:
                seen_ids.add(key)
                books.append(book)
    return books
