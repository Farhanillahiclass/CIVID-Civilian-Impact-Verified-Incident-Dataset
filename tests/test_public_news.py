from __future__ import annotations

import json
import tempfile
import unittest
import urllib.error
from datetime import datetime, timezone
from email.message import Message
from pathlib import Path

from scripts.fetch_public_news import (
    FeedError,
    download_feed,
    load_sources,
    parse_feed,
    refresh_news_cache,
    validate_source,
)

SOURCE = {
    "source_id": "test-news",
    "publisher": "Test Publisher",
    "feed_url": "https://feeds.example.test/world.xml",
    "feed_host": "feeds.example.test",
    "article_hosts": ["news.example.test"],
    "language": "en",
    "enabled": True,
    "reuse_policy": "headline_link_only",
    "terms_url": "https://example.test/terms",
    "attribution": "Test Publisher",
}
FIXED_NOW = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)
RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><item>
<title>  Sample &amp; Safe Headline </title>
<link>https://news.example.test/story/1?utm_source=feed#top</link>
<pubDate>Wed, 30 Dec 2026 11:30:00 GMT</pubDate>
<description>ignored article summary</description>
</item><item>
<title>Duplicate link</title><link>https://news.example.test/story/1</link>
</item><item>
<title>Unsafe URL</title><link>http://news.example.test/story/2</link>
</item><item>
<title>Foreign host</title><link>https://evil.example/story/3</link>
</item></channel></rss>"""


class FakeResponse:
    def __init__(self, payload: bytes, url: str | None = None, content_type: str = "application/rss+xml"):
        self.payload = payload
        self.url = url or SOURCE["feed_url"]
        self.headers = Message()
        self.headers["Content-Type"] = content_type

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def geturl(self):
        return self.url

    def read(self, size: int = -1):
        return self.payload[:size]


class PublicNewsTests(unittest.TestCase):
    def test_source_requires_https_and_matching_feed_host(self):
        with self.assertRaises(FeedError):
            validate_source(dict(SOURCE, feed_url="http://feeds.example.test/world.xml"))
        with self.assertRaises(FeedError):
            validate_source(dict(SOURCE, feed_url="https://evil.example/world.xml"))

    def test_source_rejects_non_link_reuse_policy(self):
        with self.assertRaises(FeedError):
            validate_source(dict(SOURCE, reuse_policy="full_article"))

    def test_load_sources_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sources.json"
            path.write_text(json.dumps({"schema_version": 1, "sources": [SOURCE, SOURCE]}), encoding="utf-8")
            with self.assertRaises(FeedError):
                load_sources(path)

    def test_committed_registry_has_one_reviewed_enabled_source(self):
        root = Path(__file__).resolve().parents[1]
        sources = load_sources(root / "data" / "reference" / "news_sources.json")
        enabled = [source["source_id"] for source in sources if source["enabled"]]
        self.assertEqual(enabled, ["un-news"])
        for schema_name in ("news_feed_cache.schema.json", "news_source_registry.schema.json"):
            schema = json.loads((root / "schema" / schema_name).read_text(encoding="utf-8"))
            self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")

    def test_parse_rss_normalizes_and_deduplicates_safe_links(self):
        items = parse_feed(RSS, SOURCE, retrieved_at=FIXED_NOW)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Sample & Safe Headline")
        self.assertEqual(items[0]["url"], "https://news.example.test/story/1")
        self.assertEqual(items[0]["published_at"], "2026-12-30T11:30:00Z")
        self.assertEqual(items[0]["verification_state"], "unreviewed_public_link")
        self.assertNotIn("description", items[0])
        self.assertNotIn("ignored article summary", json.dumps(items))

    def test_parse_atom_feed(self):
        atom = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry>
        <title>Atom headline</title><link href="https://news.example.test/atom/1"/>
        <updated>2026-12-30T10:00:00Z</updated></entry></feed>"""
        items = parse_feed(atom, SOURCE, retrieved_at=FIXED_NOW)
        self.assertEqual(items[0]["title"], "Atom headline")
        self.assertEqual(items[0]["published_at"], "2026-12-30T10:00:00Z")

    def test_parse_rejects_malformed_or_unsupported_xml(self):
        with self.assertRaises(FeedError):
            parse_feed(b"<rss>", SOURCE)
        with self.assertRaises(FeedError):
            parse_feed(b"<html></html>", SOURCE)

    def test_parse_enforces_payload_and_item_limits(self):
        with self.assertRaises(FeedError):
            parse_feed(b"x" * (2 * 1024 * 1024 + 1), SOURCE)
        with self.assertRaises(FeedError):
            parse_feed(RSS, SOURCE, max_items=0)
        with self.assertRaises(FeedError):
            parse_feed(RSS, SOURCE, max_items=101)

    def test_download_rejects_redirect_to_unapproved_host(self):
        def opener(*_args, **_kwargs):
            return FakeResponse(RSS, url="https://evil.example/feed.xml")
        with self.assertRaises(FeedError):
            download_feed(SOURCE, opener=opener, retries=0)

    def test_download_rejects_unexpected_content_type(self):
        def opener(*_args, **_kwargs):
            return FakeResponse(RSS, content_type="text/html")
        with self.assertRaises(FeedError):
            download_feed(SOURCE, opener=opener, retries=0)

    def test_download_rejects_oversize_response(self):
        def opener(*_args, **_kwargs):
            return FakeResponse(b"x" * 32)
        with self.assertRaises(FeedError):
            download_feed(SOURCE, opener=opener, retries=0, max_bytes=16)

    def test_download_retries_transient_http_error(self):
        attempts = {"count": 0}
        def opener(*_args, **_kwargs):
            attempts["count"] += 1
            if attempts["count"] == 1:
                raise urllib.error.HTTPError(SOURCE["feed_url"], 503, "Unavailable", Message(), None)
            return FakeResponse(RSS)
        payload = download_feed(SOURCE, opener=opener, retries=1, sleep=lambda _delay: None)
        self.assertTrue(payload.startswith(b"<?xml"))
        self.assertEqual(attempts["count"], 2)

    def test_download_does_not_retry_permanent_http_error(self):
        attempts = {"count": 0}
        def opener(*_args, **_kwargs):
            attempts["count"] += 1
            raise urllib.error.HTTPError(SOURCE["feed_url"], 403, "Forbidden", Message(), None)
        with self.assertRaises(FeedError):
            download_feed(SOURCE, opener=opener, retries=3, sleep=lambda _delay: None)
        self.assertEqual(attempts["count"], 1)

    def test_refresh_keeps_previous_items_when_all_sources_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "news.json"
            first = {
                "schema_version": 1,
                "generated_at": "2026-12-29T12:00:00Z",
                "last_successful_refresh_at": "2026-12-29T12:00:00Z",
                "status": "fresh",
                "items": [{"item_id": "old", "title": "Old headline", "published_at": "2026-12-29T10:00:00Z"}],
            }
            output.write_text(json.dumps(first), encoding="utf-8")
            def failing_opener(*_args, **_kwargs):
                raise urllib.error.HTTPError(SOURCE["feed_url"], 503, "Unavailable", Message(), None)
            result = refresh_news_cache([SOURCE], output, opener=failing_opener, retries=0, now=FIXED_NOW)
            self.assertEqual(result["status"], "stale")
            self.assertEqual(result["items"][0]["item_id"], "old")
            self.assertEqual(result["last_successful_refresh_at"], "2026-12-29T12:00:00Z")

    def test_refresh_refuses_malformed_existing_cache_without_overwriting(self):
        malformed_documents = [
            {"schema_version": 1, "items": [None]},
            {"schema_version": 1, "items": [{"item_id": "old", "also_listed_by": None}]},
            {"schema_version": 1, "items": [{"item_id": "old", "also_listed_by": [None]}]},
            {"schema_version": 1, "items": "not-a-list"},
            {"schema_version": 2, "items": []},
        ]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "news.json"
            for document in malformed_documents:
                with self.subTest(document=document):
                    original = json.dumps(document).encode("utf-8")
                    output.write_bytes(original)
                    with self.assertRaises(FeedError):
                        refresh_news_cache(
                            [SOURCE], output,
                            opener=lambda *_args, **_kwargs: FakeResponse(RSS),
                            retries=0, now=FIXED_NOW,
                        )
                    self.assertEqual(output.read_bytes(), original)

    def test_refresh_refuses_invalid_json_cache_without_overwriting(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "news.json"
            original = b"{not valid json"
            output.write_bytes(original)
            with self.assertRaises(FeedError):
                refresh_news_cache(
                    [SOURCE], output,
                    opener=lambda *_args, **_kwargs: FakeResponse(RSS),
                    retries=0, now=FIXED_NOW,
                )
            self.assertEqual(output.read_bytes(), original)

    def test_refresh_deduplicates_same_url_across_sources(self):
        second = dict(SOURCE, source_id="test-news-2", publisher="Second Publisher")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "news.json"
            def opener(*_args, **_kwargs):
                return FakeResponse(RSS)
            result = refresh_news_cache([SOURCE, second], output, opener=opener, retries=0, now=FIXED_NOW)
            self.assertEqual(result["status"], "fresh")
            self.assertEqual(result["source_success_count"], 2)
            self.assertEqual(len(result["items"]), 1)
            self.assertEqual(result["items"][0]["also_listed_by"][0]["source_id"], "test-news-2")
            self.assertTrue(output.is_file())
            json.loads(output.read_text(encoding="utf-8"))

    def test_disabled_sources_are_not_requested(self):
        disabled = dict(SOURCE, enabled=False, disabled_reason="terms review pending")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "news.json"
            def opener(*_args, **_kwargs):
                raise AssertionError("Disabled source must not be requested.")
            result = refresh_news_cache([disabled], output, opener=opener, now=FIXED_NOW)
            self.assertEqual(result["source_success_count"], 0)
            self.assertEqual(result["sources"][0]["status"], "disabled")
            self.assertEqual(result["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
