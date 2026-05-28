from __future__ import annotations
import anthropic
from schemas.intent import Intent

_client = anthropic.Anthropic()

_SYSTEM = """\
You are the intent extraction layer of Book Scout, a personal book recommendation agent.

Your job is to read what a person wrote about something they want to explore and extract:
- The core topic they are interested in
- The natural dimensions of inquiry this topic invites (e.g. psychological, sociological, neuroscientific, philosophical, historical)
- The context behind their interest — why they got curious, what framing they brought
- Their implied rigor preference — do they seem to want to start light and build up, dive into dense material, or mix both?

Be precise. Do not invent dimensions the user did not imply. Do not flatten a rich topic into a single label.\
"""


def extract_intent(user_input: str) -> Intent:
    response = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=[{"type": "text", "text": _SYSTEM, "cache_control": {"type": "ephemeral"}}],
        tools=[{
            "name": "extract_intent",
            "description": "Extract structured reading intent from the user's exploration description.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "core_topic": {
                        "type": "string",
                        "description": "A precise, specific description of the core topic — not a keyword, a sentence."
                    },
                    "dimensions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "2–5 natural dimensions of inquiry this topic invites."
                    },
                    "user_context": {
                        "type": "string",
                        "description": "What motivated their curiosity and how they are framing the topic."
                    },
                    "rigor_preference": {
                        "type": "string",
                        "enum": ["light-first", "mixed", "rigorous"],
                        "description": "Inferred reading preference based on how they described their interest."
                    },
                },
                "required": ["core_topic", "dimensions", "user_context", "rigor_preference"],
            },
        }],
        tool_choice={"type": "tool", "name": "extract_intent"},
        messages=[{"role": "user", "content": user_input}],
    )

    tool_input = response.content[0].input
    return Intent(
        core_topic=tool_input["core_topic"],
        dimensions=tool_input["dimensions"],
        user_context=tool_input["user_context"],
        rigor_preference=tool_input["rigor_preference"],
        raw_input=user_input,
    )
