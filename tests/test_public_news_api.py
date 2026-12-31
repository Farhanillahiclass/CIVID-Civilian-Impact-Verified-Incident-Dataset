from __future__ import annotations

import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from scripts.serve_public_news import (
    RefreshWorker,
    filter_news,
    make_handler,
    read_cache,
)

DOCUMENT = {
    "schema_version": 1,
    "status": "fresh",
    "generated_at": "2026-12-31T01:00:00Z",
    "last_successful_refresh_at": "2026-12-31T01:00:00Z",
    "source_success_count": 1,
    "source_count": 2,
    "items": [
        {
            "item_id": "a" * 64, "source_id": "un-news", "publisher": "UN News",
            "title": "Humanitarian update in country A",
            "url": "https://news.un.org/story/1", "published_at": "2026-12-31T00:30:00Z",
            "also_listed_by": [],
        },
        {
            "item_id": "b" * 64, "source_id": "bbc-world", "publisher": "BBC News",
            "title": "Displacement report for country B",
            "url": "https://www.bbc.com/story/2", "published_at": None,
            "also_listed_by": [{"source_id": "un-news", "publisher": "UN News"}],
        },
    ],
    "sources": [
        {"source_id": "un-news", "publisher": "UN News", "status": "ok"},
        {"source_id": "bbc-world", "publisher": "BBC News", "status": "disabled"},
    ],
    "notice": "Unreviewed public headline links.",
}


class PublicNewsApiTests(unittest.TestCase):
    def test_filter_query_source_and_pagination(self):
        result = filter_news(DOCUMENT, query="displacement", limit=10)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["items"][0]["source_id"], "bbc-world")
        by_secondary_source = filter_news(DOCUMENT, source="un-news")
        self.assertEqual(by_secondary_source["total"], 2)
        page = filter_news(DOCUMENT, limit=1, offset=1)
        self.assertEqual(page["items"][0]["item_id"], "b" * 64)
        self.assertEqual(page["total"], 2)

    def test_filter_rejects_invalid_pagination(self):
        with self.assertRaises(ValueError):
            filter_news(DOCUMENT, limit=0)
        with self.assertRaises(ValueError):
            filter_news(DOCUMENT, offset=-1)

    def test_read_cache_handles_missing_and_invalid_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "news.json"
            self.assertEqual(read_cache(path)["status"], "unavailable")
            invalid_documents = [
                {"schema_version": 2, "items": [], "sources": []},
                {**DOCUMENT, "items": [None]},
                {**DOCUMENT, "sources": [None]},
                {
                    **DOCUMENT,
                    "items": [{**DOCUMENT["items"][0], "also_listed_by": None}],
                },
                {
                    **DOCUMENT,
                    "items": [{**DOCUMENT["items"][0], "also_listed_by": [None]}],
                },
            ]
            for document in invalid_documents:
                with self.subTest(document=document):
                    path.write_text(json.dumps(document), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        read_cache(path)
            path.write_text("{broken", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_cache(path)

    def test_http_api_health_news_validation_and_404(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "news.json"
            cache.write_text(json.dumps(DOCUMENT), encoding="utf-8")
            (Path(directory) / "news.html").write_text(
                "<!doctype html><title>Public conflict & humanitarian news</title>",
                encoding="utf-8",
            )
            server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(cache))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{server.server_port}"
            try:
                with urlopen(base + "/", timeout=2) as response:
                    page = response.read().decode("utf-8")
                    self.assertEqual(response.headers.get_content_type(), "text/html")
                    self.assertIn("Public conflict & humanitarian news", page)
                    self.assertIn("Content-Security-Policy", response.headers)
                with urlopen(base + "/api/health", timeout=2) as response:
                    health = json.load(response)
                    self.assertEqual(health["status"], "fresh")
                with urlopen(base + "/api/news?q=humanitarian&limit=1", timeout=2) as response:
                    news = json.load(response)
                    self.assertEqual(news["total"], 1)
                    self.assertEqual(news["items"][0]["source_id"], "un-news")
                with self.assertRaises(HTTPError) as invalid:
                    urlopen(base + "/api/news?limit=1000", timeout=2)
                self.assertEqual(invalid.exception.code, 400)
                with self.assertRaises(HTTPError) as long_query:
                    urlopen(base + "/api/news?q=" + ("x" * 201), timeout=2)
                self.assertEqual(long_query.exception.code, 400)
                with self.assertRaises(HTTPError) as missing:
                    urlopen(base + "/private", timeout=2)
                self.assertEqual(missing.exception.code, 404)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_refresh_worker_rejects_unbounded_interval(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                RefreshWorker(Path(directory) / "sources.json", Path(directory) / "news.json", 10)

    def test_refresh_worker_lifecycle_is_explicit_and_idempotent_on_stop(self):
        with tempfile.TemporaryDirectory() as directory:
            worker = RefreshWorker(
                Path(directory) / "sources.json",
                Path(directory) / "news.json",
                60,
                refresh=lambda sources, cache: {
                    "status": "fresh",
                    "source_success_count": 0,
                    "source_count": 0,
                    "items": [],
                },
            )
            worker.stop()
            worker.start()
            worker.stop()
            worker.stop()
            self.assertFalse(worker.thread.is_alive())
            with self.assertRaises(RuntimeError):
                worker.start()


if __name__ == "__main__":
    unittest.main()
