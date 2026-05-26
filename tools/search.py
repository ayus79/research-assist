from ddgs import DDGS
from core.config import settings


def web_search(query: str) -> list[dict]:
    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=settings.max_search_results)
    return [
        {"title": r["title"], "url": r["href"], "snippet": r["body"]} for r in results
    ]
