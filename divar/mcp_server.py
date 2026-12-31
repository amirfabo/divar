"""Divar MCP server.

A local, read-only Model Context Protocol server that lets MCP clients
(Claude Desktop, Claude Code, Cursor, ...) search public Divar listings.

Design boundaries, by construction:
- Public data only. No login, no contact info, no bookmarks, no posting.
  Those methods exist in the underlying client but are never exposed here.
- Runs locally over stdio, launched by the MCP client as a subprocess.
  Requests to Divar come from the user's own machine.
- Small, polite surface: result limits are clamped and searches are
  briefly cached so an agent loop cannot hammer Divar.
"""

from __future__ import annotations

import threading
import time
from typing import Any

try:  # mcp 2.x renamed FastMCP -> MCPServer
    from mcp.server.mcpserver import MCPServer
except ImportError:  # pragma: no cover - mcp 1.x fallback
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore

from . import categories, places
from .client import Client

mcp = MCPServer("divar")

_client: Client | None = None
_lock = threading.Lock()
_cache: dict[tuple, tuple[float, Any]] = {}
_CACHE_TTL = 60.0  # seconds
_MIN_INTERVAL = 0.5  # seconds between live Divar calls
_last_call = 0.0


def _get_client() -> Client:
    global _client
    if _client is None:
        _client = Client(timeout=15, retries=2)
    return _client


def _throttle() -> None:
    global _last_call
    with _lock:
        wait = _MIN_INTERVAL - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()


def _cached(key: tuple, produce):
    now = time.monotonic()
    hit = _cache.get(key)
    if hit and now - hit[0] < _CACHE_TTL:
        return hit[1]
    _throttle()
    value = produce()
    _cache[key] = (now, value)
    return value


def _place_dict(place) -> dict:
    return {
        "id": place.id,
        "name": place.name,
        "slug": place.slug,
        "is_province": place.is_province,
    }


def _resolve_place(city: str | None, place_id: int | None):
    if place_id is not None:
        place = places.get_place_by_id(place_id=place_id)
        if place is None:
            raise ValueError(f"No Divar place with id={place_id}. Use list_places to find one.")
        return place
    if city:
        needle = city.strip().lower()
        for place in places.get_all_places():
            if place.name == city.strip() or (place.slug or "").lower() == needle:
                return place
        raise ValueError(
            f"Unknown city {city!r}. Use list_places with a query to find the exact name or slug."
        )
    return places.get_place_by_id(place_id=1)  # Tehran default


def _post_dict(post) -> dict:
    return {
        "token": post.token,
        "title": post.title,
        "url": post.url,
        "city": post.city.name if post.city else None,
        "district": post.district,
        "description": [d for d in (post.description or []) if d],
        "image_count": post.image_count,
        "thumbnail_url": post.thumbnail_url,
        "has_chat": post.has_chat,
        "is_shop": post.is_shop,
    }


@mcp.tool()
def search_posts(
    city: str | None = None,
    place_id: int | None = None,
    category: str = "ROOT",
    limit: int = 10,
) -> dict:
    """Search public Divar listings.

    Args:
        city: City name in Persian (e.g. "کرج") or English slug (e.g. "karaj").
            Defaults to Tehran when neither city nor place_id is given.
        place_id: Numeric Divar place id, as returned by list_places.
            Takes precedence over city.
        category: Category slug such as "cars", "real-estate", or "ROOT"
            for all categories. Use list_categories to discover slugs.
        limit: Maximum listings to return (1-50, default 10).
    """
    place = _resolve_place(city, place_id)
    limit = max(1, min(int(limit), 50))
    key = ("search", place.id, category, limit)

    def produce():
        client = _get_client()
        posts = list(client.get_posts(place_ids=place.id, category=category, limit=limit))
        return {
            "place": _place_dict(place),
            "category": category,
            "count": len(posts),
            "posts": [_post_dict(p) for p in posts],
        }

    return _cached(key, produce)


@mcp.tool()
def get_post(token: str) -> dict:
    """Get full details of one public Divar listing by its token.

    The token comes from search_posts results (also the last part of a
    divar.ir/v/<token> URL). Returns title, categories, publish date,
    description, structured data rows, and image URLs. Contact details
    are intentionally not available.
    """
    token = token.strip().rstrip("/").split("/")[-1]
    if not token:
        raise ValueError("token must be a Divar post token or divar.ir/v/<token> URL")
    key = ("post", token)

    def produce():
        post = _get_client().get_post(token=token)
        return {
            "token": post.token,
            "title": post.title,
            "url": post.url,
            "categories": [{"title": c.title, "slug": c.slug} for c in post.categories],
            "publish_date": post.publish_date.isoformat() if post.publish_date else None,
            "city": post.city.name if post.city else None,
            "district": post.district,
            "description": post.description,
            "data": [{"title": d.title, "value": d.value} for d in post.data],
            "image_count": post.image_count,
            "images": [
                {"url": img.url, "thumbnail_url": img.thumbnail_url, "is_video": img.is_video}
                for img in post.images
            ],
        }

    return _cached(key, produce)


@mcp.tool()
def list_places(query: str = "", limit: int = 20) -> dict:
    """List Divar places (cities/provinces), optionally filtered by a query.

    The query matches Persian names or English slugs, e.g. "کرج" or "karaj".
    Use the returned id as place_id in search_posts.
    """
    limit = max(1, min(int(limit), 100))
    needle = query.strip().lower()
    matches = [
        _place_dict(p)
        for p in places.get_all_places()
        if not needle or needle in p.name or needle in (p.slug or "").lower()
    ]
    return {"count": len(matches), "places": matches[:limit]}


@mcp.tool()
def list_categories(query: str = "", limit: int = 30) -> dict:
    """List Divar categories, optionally filtered by a Persian title query.

    Use the returned slug as the category argument in search_posts,
    e.g. query "خودرو" finds car-related categories.
    """
    limit = max(1, min(int(limit), 100))
    if query.strip():
        found = categories.get_category_by_name(title=query.strip())
    else:
        found = categories.get_all_categories()
    items = [{"title": c.title, "slug": c.slug, "path": c.path} for c in found]
    return {"count": len(items), "categories": items[:limit]}


def main() -> None:
    """Console entry point: serve over stdio (launched by the MCP client)."""
    mcp.run()


if __name__ == "__main__":
    main()
