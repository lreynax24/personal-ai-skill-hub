from __future__ import annotations
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from schemas.book import Book
from schemas.intent import Intent
from skills import (
    extract_intent,
    score_relevance,
    search_books,
    generate_adjacent_topics,
    generate_wild_card,
    fetch_reviews,
    synthesize_reviews,
    estimate_difficulty,
    map_concept_distance,
    rank_books,
    build_recommendation,
)


class BookScout:
    def run(self, user_input: str) -> str:
        self._log("Reading your prompt...")
        intent = extract_intent(user_input)
        self._log(f"Topic: {intent.core_topic}")
        self._log(f"Dimensions: {', '.join(intent.dimensions)}")

        # Discover candidates: core topic + adjacent topics in parallel
        self._log("Searching for books...")
        adjacent_topics = generate_adjacent_topics(intent)

        all_candidates: list[Book] = []
        seen_ids: set[str] = set()

        def collect(books: list[Book]) -> list[Book]:
            result = []
            for b in books:
                key = b.google_books_id or f"{b.title}::{b.author}"
                if key not in seen_ids and b.description:
                    seen_ids.add(key)
                    result.append(b)
            return result

        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = {
                pool.submit(search_books, intent.core_topic, intent): "core",
            }
            for topic in adjacent_topics:
                futures[pool.submit(search_books, topic, intent)] = "adjacent"

            for future in as_completed(futures):
                try:
                    all_candidates.extend(collect(future.result()))
                except Exception as e:
                    self._log(f"Search error: {e}", error=True)

        self._log(f"Found {len(all_candidates)} candidate books.")

        # Generate wild card
        self._log("Looking for a wild card...")
        wild_card = generate_wild_card(intent, all_candidates)
        if wild_card:
            all_candidates.append(wild_card)

        # Score relevance and keep the best 20 before enrichment
        self._log("Scoring relevance...")
        to_enrich = score_relevance(all_candidates, intent, top_n=20)
        self._log(f"Enriching top {len(to_enrich)} candidates...")
        self._enrich_candidates(to_enrich, intent)

        # Select final 6
        self._log("Selecting the final 6 books...")
        final_books = rank_books(to_enrich, intent)

        # Build recommendation
        self._log("Writing recommendation...\n")
        recommendation = build_recommendation(final_books, intent, user_input)

        return recommendation.formatted_output

    def _enrich_candidates(self, candidates: list[Book], intent: Intent) -> None:
        def enrich(book: Book) -> None:
            for attempt in range(3):
                try:
                    raw_reviews = fetch_reviews(book)
                    book.review_synthesis = synthesize_reviews(book, raw_reviews)
                    book.difficulty_score, book.difficulty_label = estimate_difficulty(book)
                    book.concept_distance, book.distance_reasoning = map_concept_distance(book, intent)
                    return
                except Exception as e:
                    if "rate_limit" in str(e) and attempt < 2:
                        wait = 10 * (attempt + 1)
                        self._log(f"Rate limited — retrying '{book.title}' in {wait}s...")
                        time.sleep(wait)
                    else:
                        raise

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = {pool.submit(enrich, b): b for b in candidates}
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    book = futures[future]
                    self._log(f"Enrichment failed for '{book.title}': {e}", error=True)
                    if not book.difficulty_label:
                        book.difficulty_score, book.difficulty_label = 3, "moderate"
                    if not book.concept_distance:
                        book.concept_distance, book.distance_reasoning = "core", ""

    @staticmethod
    def _log(message: str, error: bool = False) -> None:
        prefix = "  [!]" if error else "  ..."
        print(f"{prefix} {message}", file=sys.stderr)
