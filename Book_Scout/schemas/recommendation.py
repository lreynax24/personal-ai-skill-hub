from __future__ import annotations
from dataclasses import dataclass
from .book import Book


@dataclass
class Recommendation:
    narrative: str
    core_books: list[Book]      # 3 books, light → rigorous
    adjacent_books: list[Book]  # 2 books, different lenses
    wild_card: Book             # 1 book, agent's genuine pick
    formatted_output: str = ""  # final rendered string for display
