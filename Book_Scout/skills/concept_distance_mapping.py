from __future__ import annotations
import anthropic
from schemas.book import Book
from schemas.intent import Intent

_client = anthropic.Anthropic()

_SYSTEM = """\
You map the conceptual distance between a book and a user's core topic for Book Scout.

Assign one of three positions:
- core: directly addresses the user's topic — this is exactly what they are looking for
- adjacent: approaches the topic from a related discipline or angle — enriches without being the main thing
- wildcard: surprising, unexpected connection — genuinely relevant but the user would not have searched for this

Also write one sentence explaining why it belongs in that position.\
"""


def map_concept_distance(book: Book, intent: Intent) -> tuple[str, str]:
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=256,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        tools=[{
            "name": "map_distance",
            "description": "Map the book's conceptual distance from the core topic.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "distance": {
                        "type": "string",
                        "enum": ["core", "adjacent", "wildcard"]
                    },
                    "reasoning": {"type": "string"},
                },
                "required": ["distance", "reasoning"],
            },
        }],
        tool_choice={"type": "tool", "name": "map_distance"},
        messages=[{
            "role": "user",
            "content": (
                f"Core topic: {intent.core_topic}\n"
                f"Dimensions: {', '.join(intent.dimensions)}\n\n"
                f"Book: {book.title} by {book.author}\n"
                f"Description: {book.description[:500]}"
            )
        }],
    )

    result = response.content[0].input
    return result["distance"], result["reasoning"]
