from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class Book:
    title: str
    author: str
    description: str
    published_date: str = ""
    categories: list[str] = field(default_factory=list)
    google_books_id: str = ""
    thumbnail_url: str = ""
    page_count: int = 0

    # Pricing (from Google Books saleInfo)
    price: str = ""           # e.g. "$14.99" or "Not available"
    buy_link: str = ""

    # Enriched by skills
    review_synthesis: str = ""
    difficulty_score: int = 0        # 1–5
    difficulty_label: str = ""       # light / accessible / moderate / rigorous / academic
    concept_distance: str = ""       # core / adjacent / wildcard
    distance_reasoning: str = ""
    layer: str = ""                  # final assignment: core / adjacent / wildcard
    why_selected: str = ""

    def __str__(self) -> str:
        return f"{self.title} by {self.author}"
