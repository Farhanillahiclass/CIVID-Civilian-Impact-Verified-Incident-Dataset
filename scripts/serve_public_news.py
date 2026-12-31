#!/usr/bin/env python3
"""Serve the local public-news cache through a small read-only HTTP API."""
from __future__ import annotations

import argparse
import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable
from urllib.parse import parse_qs, urlsplit

try:
    # Package import for tests and module execution from the repository root.
    from scripts.fetch_public_news import FeedError, load_sources, refresh_news_cache
except ModuleNotFoundError as exc:
    # Direct CLI execution sets sys.path[0] to the scripts directory. Do not
    # mask a missing dependency raised from inside fetch_public_news itself.
    if exc.name not in {"scripts", "scripts.fetch_public_news"}:
        raise
    from fetch_public_news import FeedError, load_sources, refresh_news_cache

LOGGER = logging.getLogger("civid.public_news_api")
MAX_CACHE_BYTES = 16 * 1024 * 1024
DEFAULT_CACHE = Path("output/news_feed.json")
DEFAULT_SOURCES = Path("data/reference/news_sources.json")


def read_cache(path: Path) -> dict:
    try:
        if not path.is_file():
            return {
                "schema_version": 1,
                "status": "unavailable",
                "generated_at": None,
                "last_successful_refresh_at": None,
                "source_success_count": 0,
                "source_count": 0,
                "items": [],
                "sources": [],
                "notice": "No public news cache is available yet.",
            }
        if path.stat().st_size > MAX_CACHE_BYTES:
            raise ValueError("News cache exceeds the configured read limit.")
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read news cache: {type(exc).__name__}") from exc
    if not isinstance(document, dict) or document.get("schema_version") != 1:
        raise ValueError("News cache has an unsupported schema.")
    if not isinstance(document.get("items"), list) or not isinstance(document.get("sources"), list):
        raise ValueError("News cache is missing item or source lists.")
    if any(not isinstance(item, dict) for item in document["items"]):
        raise ValueError("News cache contains a malformed item.")
    if any(not isinstance(source, dict) for source in document["sources"]):
        raise ValueError("News cache contains a malformed source.")
    for item in document["items"]:
        also_listed_by = item.get("also_listed_by", [])
        if not isinstance(also_listed_by, list) or any(
            not isinstance(entry, dict) for entry in also_listed_by
        ):
            raise ValueError("News cache contains malformed secondary-source metadata.")
    return document


def filter_news(
    document: dict,
    *,
    query: str = "",
    source: str = "",
    limit: int = 50,
    offset: int = 0,
) -> dict:
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")
    if not 0 <= offset <= 100000:
        raise ValueError("offset must be between 0 and 100000.")
    normalized_query = query.casefold().strip()
    normalized_source = source.casefold().strip()
    all_items = document["items"]
    matched = []
    for item in all_items:
        if not isinstance(item, dict):
            continue
        if normalized_source and normalized_source not in {
            str(item.get("source_id", "")).casefold(),
            str(item.get("publisher", "")).casefold(),
        }:
            also_listed = item.get("also_listed_by", [])
            if not isinstance(also_listed, list) or not any(
                normalized_source in {
                    str(entry.get("source_id", "")).casefold(),
                    str(entry.get("publisher", "")).casefold(),
                }
                for entry in also_listed if isinstance(entry, dict)
            ):
                continue
        searchable = " ".join((
            str(item.get("title", "")),
            str(item.get("publisher", "")),
            str(item.get("source_id", "")),
        )).casefold()
        if normalized_query and normalized_query not in searchable:
            continue
        matched.append(item)
    return {
        "schema_version": 1,
        "status": document.get("status", "unavailable"),
        "generated_at": document.get("generated_at"),
        "last_successful_refresh_at": document.get("last_successful_refresh_at"),
        "source_success_count": document.get("source_success_count", 0),
        "source_count": document.get("source_count", len(document.get("sources", []))),
        "total": len(matched),
        "offset": offset,
        "limit": limit,
        "items": matched[offset:offset + limit],
        "sources": document.get("sources", []),
        "notice": document.get("notice", "Unreviewed public headline links; consult original publishers."),
    }


def make_handler(cache_path: Path):
    class NewsHandler(BaseHTTPRequestHandler):
        server_version = "CIVIDNewsAPI/1.0"

        def _send_json(self, status: int, value: dict) -> None:
            payload = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self) -> None:
            parsed = urlsplit(self.path)
            if parsed.path in {"/", "/news", "/news.html"}:
                page_path = cache_path.parent / "news.html"
                try:
                    if not page_path.is_file() or page_path.stat().st_size > 1024 * 1024:
                        self._send_json(503, {"error": "dashboard_unavailable"})
                        return
                    payload = page_path.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(payload)))
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("X-Content-Type-Options", "nosniff")
                    self.send_header("Referrer-Policy", "no-referrer")
                    self.send_header("Content-Security-Policy", "default-src 'self'; connect-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src 'none'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
                    self.end_headers()
                    self.wfile.write(payload)
                except OSError:
                    self._send_json(500, {"error": "dashboard_read_failed"})
                return
            if parsed.path not in {"/api/news", "/api/health"}:
                self._send_json(404, {"error": "not_found"})
                return
            try:
                document = read_cache(cache_path)
                if parsed.path == "/api/health":
                    self._send_json(200, {
                        "service": "civid-public-news",
                        "status": document.get("status", "unavailable"),
                        "generated_at": document.get("generated_at"),
                        "last_successful_refresh_at": document.get("last_successful_refresh_at"),
                        "source_success_count": document.get("source_success_count", 0),
                        "source_count": document.get("source_count", 0),
                        "cache_available": cache_path.is_file(),
                    })
                    return
                params = parse_qs(parsed.query, keep_blank_values=True, max_num_fields=10)
                query = params.get("q", [""])[0]
                source = params.get("source", [""])[0]
                if len(query) > 200 or len(source) > 100:
                    raise ValueError("q must be at most 200 characters and source at most 100 characters.")
                limit = int(params.get("limit", ["50"])[0])
                offset = int(params.get("offset", ["0"])[0])
                result = filter_news(document, query=query, source=source, limit=limit, offset=offset)
                self._send_json(200, result)
            except (ValueError, TypeError) as exc:
                self._send_json(400, {"error": "invalid_request", "message": str(exc)})
            except OSError:
                self._send_json(500, {"error": "cache_read_failed"})

        def log_message(self, format: str, *args) -> None:
            LOGGER.info("%s - %s", self.address_string(), format % args)

    return NewsHandler


class RefreshWorker:
    def __init__(
        self,
        sources_path: Path,
        cache_path: Path,
        interval: int,
        *,
        refresh: Callable = refresh_news_cache,
    ) -> None:
        if interval < 60 or interval > 86400:
            raise ValueError("refresh interval must be between 60 and 86400 seconds.")
        self.sources_path = sources_path
        self.cache_path = cache_path
        self.interval = interval
        self.refresh = refresh
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._run, name="civid-news-refresh", daemon=True)
        self._started = False
        self._lifecycle_lock = threading.Lock()

    def start(self) -> None:
        with self._lifecycle_lock:
            if self._started:
                raise RuntimeError("refresh worker can only be started once.")
            self._started = True
            self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()
        if self._started and self.thread.is_alive():
            self.thread.join(timeout=5)
            if self.thread.is_alive():
                LOGGER.warning("News refresh worker did not stop within five seconds.")

    def _run(self) -> None:
        while not self.stop_event.is_set():
            try:
                sources = load_sources(self.sources_path)
                result = self.refresh(sources, self.cache_path)
                LOGGER.info(
                    "News refresh status=%s successful_sources=%s/%s items=%s",
                    result.get("status"), result.get("source_success_count"),
                    result.get("source_count"), len(result.get("items", [])),
                )
            except Exception:
                # A provider/parser regression must not silently kill scheduled
                # refreshes; retain the last-known-good cache and try next cycle.
                LOGGER.exception("Scheduled news refresh failed unexpectedly.")
            if self.stop_event.wait(self.interval):
                break


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1", help="Bind address; use 0.0.0.0 only behind a trusted reverse proxy.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES)
    parser.add_argument("--refresh-interval", type=int, default=1800)
    parser.add_argument("--no-auto-refresh", action="store_true")
    parser.add_argument("--log-level", choices=("DEBUG", "INFO", "WARNING", "ERROR"), default="INFO")
    args = parser.parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(asctime)s %(levelname)s %(message)s")
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535.")
    if not args.no_auto_refresh and not 60 <= args.refresh_interval <= 86400:
        parser.error("--refresh-interval must be between 60 and 86400 seconds.")
    if args.host == "0.0.0.0":
        LOGGER.warning("Binding publicly; put this service behind TLS, access controls and a trusted reverse proxy.")
    server = ThreadingHTTPServer((args.host, args.port), make_handler(args.cache))
    server.daemon_threads = True
    worker = None
    if not args.no_auto_refresh:
        worker = RefreshWorker(args.sources, args.cache, args.refresh_interval)
        worker.start()
    LOGGER.info("CIVID read-only news API listening on http://%s:%s", args.host, args.port)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        LOGGER.info("Stopping server.")
    finally:
        server.shutdown()
        server.server_close()
        if worker:
            worker.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
