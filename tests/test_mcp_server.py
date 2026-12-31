import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from divar import mcp_server as server


def fake_post(token="abc123"):
    return SimpleNamespace(
        token=token,
        title="Test sofa",
        url=f"https://divar.ir/v/{token}",
        city=SimpleNamespace(name="کرج"),
        district="گوهردشت",
        description=["تمیز", None, ""],
        image_count=2,
        thumbnail_url="https://example.invalid/thumb.jpg",
        has_chat=True,
        is_shop=False,
    )


class FakeClient:
    def get_posts(self, place_ids, category, limit):
        assert category == "ROOT"
        return [fake_post() for _ in range(min(limit, 3))]

    def get_post(self, token):
        return SimpleNamespace(
            token=token,
            title="Test sofa",
            url=f"https://divar.ir/v/{token}",
            categories=[SimpleNamespace(title="خانه", slug="home")],
            publish_date=None,
            city=SimpleNamespace(name="کرج"),
            district="گوهردشت",
            description="A sofa",
            data=[SimpleNamespace(title="قیمت", value="۱۰۰")],
            image_count=1,
            images=[SimpleNamespace(url="u", thumbnail_url="t", is_video=False)],
        )


class ServerTests(unittest.TestCase):
    def setUp(self):
        server._cache.clear()

    def test_list_places_finds_karaj_by_slug(self):
        result = server.list_places(query="karaj")
        self.assertTrue(any(p["slug"] == "karaj" for p in result["places"]))

    def test_list_categories_query(self):
        result = server.list_categories(query="خودرو")
        self.assertGreater(result["count"], 0)
        self.assertTrue(all("slug" in c for c in result["categories"]))

    def test_search_posts_clamps_and_serializes(self):
        with patch.object(server, "_get_client", return_value=FakeClient()):
            result = server.search_posts(city="karaj", limit=500)
        self.assertEqual(result["place"]["slug"], "karaj")
        self.assertEqual(result["count"], 3)
        self.assertEqual(result["posts"][0]["description"], ["تمیز"])

    def test_get_post_accepts_url(self):
        with patch.object(server, "_get_client", return_value=FakeClient()):
            result = server.get_post(token="https://divar.ir/v/abc123")
        self.assertEqual(result["token"], "abc123")
        self.assertEqual(result["data"][0]["title"], "قیمت")

    def test_unknown_city_raises(self):
        with self.assertRaises(ValueError):
            server.search_posts(city="not-a-city")


if __name__ == "__main__":
    unittest.main()
