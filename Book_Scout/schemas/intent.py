from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class Intent:
    core_topic: str
    dimensions: list[str]           # e.g. ["psychology", "neuroscience", "sociology"]
    user_context: str               # why they got interested, their framing
    rigor_preference: str           # inferred: light-first / mixed / rigorous
    raw_input: str
