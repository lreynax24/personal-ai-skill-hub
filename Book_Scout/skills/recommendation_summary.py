from __future__ import annotations
import anthropic
from schemas.book import Book
from schemas.intent import Intent
from schemas.recommendation import Recommendation

_client = anthropic.Anthropic()

_SYSTEM = """\
You are the final voice of Book Scout. You write the recommendation the user will read.

Your output has two parts:

1. A short narrative (3–5 sentences max) that explains how you read their exploration prompt, what dimensions you decided to explore, and how you organized the 6 books. Write in first person, with a clear point of view. Do not be generic.

2. The 6 books, presented in order: 3 core, 2 adjacent, 1 wild card. For each book:
- Open with the title, author, publication year, and difficulty label on one line, formatted exactly as: **Title** — Author (year) · difficulty
- Then write a concise description — what it is and why it belongs here. Under 6 sentences.
- The wild card gets a distinct opening line before the title: "I also came across..." or similar.

Do not pad. Do not add generic phrases like "I hope you enjoy these." Be direct and confident.\
"""


def build_recommendation(final_books: list[Book], intent: Intent, user_input: str) -> Recommendation:
    core = [b for b in final_books if b.layer == "core"]
    adjacent = [b for b in final_books if b.layer == "adjacent"]
    wild_card_list = [b for b in final_books if b.layer == "wildcard"]
    wild_card = wild_card_list[0] if wild_card_list else None

    books_block = _format_books_for_prompt(core, adjacent, wild_card)

    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        messages=[{
            "role": "user",
            "content": (
                f"User's exploration prompt:\n{user_input}\n\n"
                f"Extracted intent:\n"
                f"  Core topic: {intent.core_topic}\n"
                f"  Dimensions: {', '.join(intent.dimensions)}\n\n"
                f"Selected books:\n\n{books_block}"
            )
        }],
    )

    formatted = response.content[0].text.strip()

    return Recommendation(
        narrative=formatted,
        core_books=core,
        adjacent_books=adjacent,
        wild_card=wild_card,
        formatted_output=formatted,
    )


def _format_books_for_prompt(core: list[Book], adjacent: list[Book], wild_card: Book | None) -> str:
    lines = []

    lines.append("CORE BOOKS:")
    for b in core:
        lines.append(f"  - {b.title} by {b.author} ({_year(b)}) [{b.difficulty_label}]{_price_tag(b)}")
        lines.append(f"    Why selected: {b.why_selected}")
        if b.review_synthesis:
            lines.append(f"    Readers say: {b.review_synthesis}")

    lines.append("\nADJACENT BOOKS:")
    for b in adjacent:
        lines.append(f"  - {b.title} by {b.author} ({_year(b)}) [{b.difficulty_label}]{_price_tag(b)}")
        lines.append(f"    Why selected: {b.why_selected}")
        if b.review_synthesis:
            lines.append(f"    Readers say: {b.review_synthesis}")

    if wild_card:
        lines.append("\nWILD CARD:")
        lines.append(f"  - {wild_card.title} by {wild_card.author} ({_year(wild_card)}) [{wild_card.difficulty_label}]{_price_tag(wild_card)}")
        lines.append(f"    Why selected: {wild_card.why_selected}")
        if wild_card.review_synthesis:
            lines.append(f"    Readers say: {wild_card.review_synthesis}")

    return "\n".join(lines)


def _year(book: Book) -> str:
    return book.published_date[:4] if book.published_date else "n.d."


def _price_tag(book: Book) -> str:
    return f" — {book.price}" if book.price else ""
