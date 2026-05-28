from __future__ import annotations
import anthropic
from schemas.book import Book
from schemas.intent import Intent

_client = anthropic.Anthropic()

_SYSTEM = """\
You are the final selector for Book Scout. You choose the 6 books the user will receive.

You will receive a list of candidate books, each with metadata, difficulty, concept distance, and review synthesis.

Select exactly:
- 3 core books: directly on the user's topic. They must have a clear difficulty progression — one light/accessible, one moderate, one rigorous/academic. If two are very similar in difficulty, prefer the one with stronger reviews.
- 2 adjacent books: from genuinely different disciplines or perspectives. They should widen the lens, not repeat what the core books cover.
- 1 wild card: the most surprising and interesting find — the one a knowledgeable friend would point you to.

For each book selected, write a concise explanation (under 6 sentences) of why it was chosen and what the reader will get from it.
Be opinionated. You are not retrieving results — you are making a recommendation.\
"""


def rank_books(candidates: list[Book], intent: Intent) -> list[Book]:
    candidate_summaries = []
    for i, b in enumerate(candidates):
        candidate_summaries.append(
            f"[{i}] {b.title} by {b.author}\n"
            f"    Difficulty: {b.difficulty_label} ({b.difficulty_score})\n"
            f"    Distance: {b.concept_distance}\n"
            f"    Description: {b.description[:300]}\n"
            f"    Reviews: {b.review_synthesis or 'No review data'}"
        )

    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        tools=[{
            "name": "select_final_books",
            "description": "Select the final 6 books.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "core_books": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "index": {"type": "integer"},
                                "why_selected": {"type": "string"},
                            },
                            "required": ["index", "why_selected"],
                        },
                        "minItems": 3,
                        "maxItems": 3,
                    },
                    "adjacent_books": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "index": {"type": "integer"},
                                "why_selected": {"type": "string"},
                            },
                            "required": ["index", "why_selected"],
                        },
                        "minItems": 2,
                        "maxItems": 2,
                    },
                    "wild_card": {
                        "type": "object",
                        "properties": {
                            "index": {"type": "integer"},
                            "why_selected": {"type": "string"},
                        },
                        "required": ["index", "why_selected"],
                    },
                },
                "required": ["core_books", "adjacent_books", "wild_card"],
            },
        }],
        tool_choice={"type": "tool", "name": "select_final_books"},
        messages=[{
            "role": "user",
            "content": (
                f"Core topic: {intent.core_topic}\n"
                f"Dimensions: {', '.join(intent.dimensions)}\n"
                f"Rigor preference: {intent.rigor_preference}\n\n"
                f"Candidates:\n\n" + "\n\n".join(candidate_summaries)
            )
        }],
    )

    selection = response.content[0].input
    final_books = []

    for entry in selection["core_books"]:
        book = candidates[entry["index"]]
        book.layer = "core"
        book.why_selected = entry["why_selected"]
        final_books.append(book)

    for entry in selection["adjacent_books"]:
        book = candidates[entry["index"]]
        book.layer = "adjacent"
        book.why_selected = entry["why_selected"]
        final_books.append(book)

    wc = selection["wild_card"]
    book = candidates[wc["index"]]
    book.layer = "wildcard"
    book.why_selected = wc["why_selected"]
    final_books.append(book)

    return final_books
