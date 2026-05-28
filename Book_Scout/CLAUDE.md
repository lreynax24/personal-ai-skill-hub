# Book Scout

A personal AI agent that scouts books based on what you want to explore.
Lives at `/Users/luisreyna/My_AI_Tools/Book_Scout`.
Part of the `personal-ai-skills-hub` GitHub repository.

## What it does

User writes a free-form paragraph describing what they want to explore, why they
got curious, and what angles interest them. The agent returns 6 curated books —
no questions asked, fully autonomous.

## The 6-book structure

| Layer | Count | Role |
|---|---|---|
| Core | 3 | Directly on topic — light entry → progressively rigorous |
| Adjacent | 2 | Different disciplines that widen the picture |
| Wild card | 1 | Agent's genuine judgment — "found this, thought you'd like it" |

## Design decisions

- **No back-and-forth** — agent infers all dimensions from the input paragraph.
  It should feel like a knowledgeable friend, not ChatGPT.
- **Small graph** — 6 books is intentional. Not a bibliography, a curated set.
- **Reviews are a validation step** — agent reads reviews before finalizing picks,
  not just to show them. Catches books that don't deliver on their description.
- **Wild card uses Claude's knowledge** — validated against Google Books API,
  but the suggestion comes from Claude's judgment, not search results.
- **Stateless for now** — no user profile or seen-books memory yet.
  Deferred until the core pipeline is tested more.

## Stack

- Python 3.8+ (uses `from __future__ import annotations` for compatibility)
- Anthropic SDK (`claude-sonnet-4-6`)
- Google Books API — book search and metadata
- Tavily API — review fetching via web search
- `httpx`, `python-dotenv`

## How to run

```bash
# Edit your exploration prompt
nano /Users/luisreyna/My_AI_Tools/Book_Scout/prompt.txt

# Run from anywhere
bscout

# Or directly
cd /Users/luisreyna/My_AI_Tools/Book_Scout
python3 run.py
```

Output is printed to terminal and saved to `logs/YYYY-MM-DD_HH-MM-SS.txt`.

## Key files

```
run.py                          — entry point, reads prompt.txt, saves logs
agents/book_scout.py            — main orchestrator, caps enrichment at 20 books
skills/intent_extraction.py     — parses user paragraph into structured intent
skills/book_search.py           — generates queries, calls Google Books
skills/adjacent_topic_generation.py  — finds neighboring disciplines to explore
skills/serendipity_generation.py     — generates the wild card via Claude's knowledge
skills/review_fetching.py       — fetches reviews via Tavily
skills/review_synthesis.py      — synthesizes reviews into 1–2 sentences
skills/difficulty_estimation.py — scores 1–5, labels light→academic
skills/concept_distance_mapping.py   — assigns core / adjacent / wildcard
skills/book_ranking.py          — selects final 6, writes why_selected
skills/recommendation_summary.py     — writes the final output the user reads
connectors/google_books.py      — Google Books API wrapper, extracts price from saleInfo
connectors/tavily.py            — Tavily search API wrapper
```

## API keys

Stored in `.env` (never commit this file):
- `ANTHROPIC_API_KEY`
- `GOOGLE_BOOKS_API_KEY`
- `TAVILY_API_KEY`

## Known constraints

- Anthropic rate limits: enrichment capped at 20 candidates, max 2 concurrent
  workers, with retry + backoff on 429 errors.
- Google Books prices are Google Play prices — not Amazon. Coverage is partial.
- Amazon pricing requires Amazon Associates API (affiliate program signup).

## Deferred / next up

- User profile and seen-books memory (after more testing)
- Amazon price connector (after Associates signup)
- UI — leaning toward Streamlit, deferred since this is used infrequently
- Push to `personal-ai-skills-hub` on GitHub (needs PAT setup)
