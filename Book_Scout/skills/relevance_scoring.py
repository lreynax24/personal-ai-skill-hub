from __future__ import annotations
import anthropic
from schemas.book import Book
from schemas.intent import Intent

_client = anthropic.Anthropic()

_SYSTEM = """\
You are the relevance filter for Book Scout.

Given a list of candidate books and the user's exploration intent, select the most
relevant ones. A book is relevant if it genuinely addresses the topic or one of its
natural dimensions — psychology, neuroscience, sociology, philosophy, etc.

Exclude books that are clearly off-topic, overly academic in an unrelated field,
or whose description suggests a poor match. When in doubt, keep it.\
"""


def score_relevance(candidates: list[Book], intent: Intent, top_n: int = 20) -> list[Book]:
    if len(candidates) <= top_n:
        return candidates

    summaries = []
    for i, b in enumerate(candidates):
        summaries.append(
            f"[{i}] {b.title} by {b.author}\n"
            f"    {b.description[:200]}"
        )

    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        tools=[{
            "name": "select_relevant",
            "description": f"Return the indices of the {top_n} most relevant books.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "indices": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "minItems": min(top_n, len(candidates)),
                        "maxItems": top_n,
                        "description": f"Indices of the top {top_n} most relevant books.",
                    }
                },
                "required": ["indices"],
            },
        }],
        tool_choice={"type": "tool", "name": "select_relevant"},
        messages=[{
            "role": "user",
            "content": (
                f"Core topic: {intent.core_topic}\n"
                f"Dimensions: {', '.join(intent.dimensions)}\n\n"
                f"Candidates:\n\n" + "\n\n".join(summaries)
            )
        }],
    )

    indices = response.content[0].input["indices"]
    return [candidates[i] for i in indices if i < len(candidates)]
