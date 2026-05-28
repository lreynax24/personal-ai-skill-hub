import os
import httpx


_BASE_URL = "https://api.search.brave.com/res/v1/web/search"


def search_brave(query: str, max_results: int = 5) -> list[dict]:
    api_key = os.environ.get("BRAVE_SEARCH_API_KEY")
    if not api_key:
        raise EnvironmentError("BRAVE_SEARCH_API_KEY is not set.")

    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "X-Subscription-Token": api_key,
    }
    params = {"q": query, "count": max_results}

    response = httpx.get(_BASE_URL, headers=headers, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    results = []
    for item in data.get("web", {}).get("results", []):
        results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "description": item.get("description", ""),
        })
    return results
