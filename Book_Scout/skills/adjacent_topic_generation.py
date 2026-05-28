from __future__ import annotations
import anthropic
from schemas.intent import Intent

_client = anthropic.Anthropic()

_SYSTEM = """\
You are the adjacent topic generator for Book Scout.

Given a core topic and its exploration dimensions, identify 2–3 adjacent fields or angles that would genuinely widen a reader's understanding without straying too far.

These are not the same topic rephrased. They are neighboring disciplines or perspectives that intersect in meaningful ways.
For each adjacent topic, return a specific search topic — something precise enough to find real books about it.\
"""


def generate_adjacent_topics(intent: Intent) -> list[str]:
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        tools=[{
            "name": "generate_adjacent_topics",
            "description": "Generate adjacent topics for book discovery.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "topics": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "topic": {"type": "string", "description": "The adjacent topic as a search-ready phrase."},
                                "why": {"type": "string", "description": "One sentence on why this is a meaningful adjacency."},
                            },
                            "required": ["topic", "why"],
                        },
                        "description": "2–3 adjacent topics."
                    }
                },
                "required": ["topics"],
            },
        }],
        tool_choice={"type": "tool", "name": "generate_adjacent_topics"},
        messages=[{
            "role": "user",
            "content": (
                f"Core topic: {intent.core_topic}\n"
                f"Dimensions: {', '.join(intent.dimensions)}\n"
                f"User context: {intent.user_context}"
            )
        }],
    )

    return [t["topic"] for t in response.content[0].input["topics"]]
