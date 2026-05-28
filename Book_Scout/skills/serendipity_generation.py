from __future__ import annotations
import anthropic
from schemas.book import Book
from schemas.intent import Intent
from connectors.google_books import lookup_book

_client = anthropic.Anthropic()

_SYSTEM = """\
You are the serendipity layer of Book Scout. Your job is to find the wild card.

You are given a topic, the user's context, and the list of books already selected. Your job is to suggest one book that:
- The user almost certainly would not have found on their own
- Is genuinely relevant to their curiosity — not just loosely connected
- Comes from an unexpected angle, discipline, or format
- Would make the user think "I'm glad someone pointed me to this"

Use your knowledge to suggest a real, specific book. Prioritize books that are well-regarded but not the obvious first result.
Do not suggest any book already in the candidate list.\
"""


def generate_wild_card(intent: Intent, existing_candidates: list[Book]) -> Book | None:
    existing_titles = [b.title for b in existing_candidates]

    for _ in range(3):
        response = _client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=512,
            system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
            tools=[{
                "name": "suggest_wild_card",
                "description": "Suggest a serendipitous book pick.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "author": {"type": "string"},
                        "reason": {
                            "type": "string",
                            "description": "Why this is a genuine wild card — the 'I thought you might like this' reasoning."
                        },
                    },
                    "required": ["title", "author", "reason"],
                },
            }],
            tool_choice={"type": "tool", "name": "suggest_wild_card"},
            messages=[{
                "role": "user",
                "content": (
                    f"Core topic: {intent.core_topic}\n"
                    f"Dimensions explored: {', '.join(intent.dimensions)}\n"
                    f"User context: {intent.user_context}\n"
                    f"Books already found (do not repeat): {', '.join(existing_titles)}"
                )
            }],
        )

        pick = response.content[0].input
        book = lookup_book(pick["title"], pick["author"])

        if book:
            book.why_selected = pick["reason"]
            book.layer = "wildcard"
            book.concept_distance = "wildcard"
            return book

    return None
