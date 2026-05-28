from __future__ import annotations
import anthropic
from schemas.book import Book

_client = anthropic.Anthropic()

_SYSTEM = """\
You estimate the reading difficulty and rigor level of books for Book Scout.

Given a book's metadata, assign:
- A difficulty score from 1 (very light, narrative, no prior knowledge needed) to 5 (dense, academic, requires significant background)
- A difficulty label: light / accessible / moderate / rigorous / academic

Base your estimate on the description, categories, author background, and page count if available.
Be honest — a popular science book is not the same as a peer-reviewed textbook.\
"""


def estimate_difficulty(book: Book) -> tuple[int, str]:
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=256,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        tools=[{
            "name": "estimate_difficulty",
            "description": "Estimate book difficulty.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "score": {"type": "integer", "minimum": 1, "maximum": 5},
                    "label": {
                        "type": "string",
                        "enum": ["light", "accessible", "moderate", "rigorous", "academic"]
                    },
                },
                "required": ["score", "label"],
            },
        }],
        tool_choice={"type": "tool", "name": "estimate_difficulty"},
        messages=[{
            "role": "user",
            "content": (
                f"Title: {book.title}\n"
                f"Author: {book.author}\n"
                f"Categories: {', '.join(book.categories)}\n"
                f"Page count: {book.page_count}\n"
                f"Description: {book.description[:600]}"
            )
        }],
    )

    result = response.content[0].input
    return result["score"], result["label"]
