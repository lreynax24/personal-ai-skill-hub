from __future__ import annotations
import anthropic
from schemas.book import Book

_client = anthropic.Anthropic()

_SYSTEM = """\
You synthesize reader reviews for Book Scout.

Given a book and snippets from reader reviews, write 1–2 sentences summarizing what actual readers say about the experience of reading it.
Focus on: who finds it valuable, whether it delivers on its premise, and anything that would help someone decide to read it.
Do not summarize the book's content — synthesize reader reactions.\
"""


def synthesize_reviews(book: Book, raw_reviews: str) -> str:
    if not raw_reviews.strip():
        return ""

    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=256,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        messages=[{
            "role": "user",
            "content": (
                f"Book: {book.title} by {book.author}\n\n"
                f"Review snippets:\n{raw_reviews}"
            )
        }],
    )

    return response.content[0].text.strip()
