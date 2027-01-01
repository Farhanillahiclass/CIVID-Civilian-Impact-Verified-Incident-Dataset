#!/usr/bin/env python3
"""Fetch public RSS/Atom headlines into a bounded, link-only research cache.

This module is intentionally separate from CIVID's aggregate research data
pipeline. It never downloads article bodies or stores incident-level details.
"""
from __future__ import annotations

import argparse
import email.utils
import hashlib
import html
import json
import logging
import os
import re
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Iterable
from xml.etree.ElementTree import Element

LOGGER = logging.getLogger("civid.public_news")
MAX_FEED_BYTES = 2 * 1024 * 1024
MAX_ITEMS_PER_SOURCE = 100
MAX_TITLE_LENGTH = 500
USER_AGENT = "CIVID-Research-NewsLinkFetcher/1.0 (+https://github.com/Farhanillahiclass/CIVID-Civilian-Impact-Verified-Incident-Dataset)"


class FeedError(Exception):
    """A source feed could not be safely retrieved or parsed."""


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso_utc(value: datetime | None = None) -> str:
    current = value or utc_now()
    if current.tzinfo is None:
        raise ValueError("Datetime must be timezone-aware.")
    return current.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].split(":")[-1].lower()


def _child_text(element: Element, names: set[str]) -> str | None:
    for child in list(element):
        if _local_name(child.tag) in names:
            if _local_name(child.tag) == "link":
                href = child.attrib.get("href")
                if href:
                    return href.strip()
            if child.text and child.text.strip():
                return child.text.strip()
    return None


def _parse_date(raw: str | None) -> str | None:
    if not raw:
        return None
    try:
        parsed = email.utils.parsedate_to_datetime(raw)
    except (TypeError, ValueError, OverflowError):
        try:
            parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return iso_utc(parsed)


def _clean_title(value: str | None) -> str | None:
    if not value:
        return None
    parser = _TextExtractor()
    try:
        parser.feed(value)
        parser.close()
        text = " ".join(" ".join(parser.parts).split())
    except Exception:
        text = " ".join(html.unescape(re.sub(r"<[^>]*>", " ", value)).split())
    if not text:
        return None
    return text[:MAX_TITLE_LENGTH]


def _safe_https_url(value: str | None, allowed_hosts: Iterable[str]) -> str | None:
    if not value or len(value) > 4096:
        return None
    try:
        parsed = urllib.parse.urlsplit(value.strip())
        host = (parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme.lower() != "https" or not host or parsed.username or parsed.password:
            return None
        if host not in {item.lower().rstrip(".") for item in allowed_hosts}:
            return None
        if parsed.port not in (None, 443):
            return None
        query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
        query = [
            (key, val)
            for key, val in query
            if not key.lower().startswith("utm_")
            and key.lower() not in {"fbclid", "gclid", "mc_cid", "mc_eid"}
        ]
        return urllib.parse.urlunsplit(
            ("https", parsed.netloc.lower(), parsed.path or "/", urllib.parse.urlencode(query), "")
        )
    except (ValueError, UnicodeError):
        return None


def validate_source(source: object) -> dict:
    if not isinstance(source, dict):
        raise FeedError("Source configuration entry must be an object.")
    required = (
        "source_id", "publisher", "feed_url", "feed_host",
        "language", "terms_url", "attribution",
    )
    if any(not isinstance(source.get(key), str) or not source[key].strip() for key in required):
        raise FeedError("Source configuration is missing required text fields.")
    if not isinstance(source.get("enabled"), bool):
        raise FeedError("Source enabled flag must be boolean.")
    if source.get("reuse_policy") != "headline_link_only":
        raise FeedError("Only headline_link_only reuse policy is supported.")
    feed_url = _safe_https_url(source["feed_url"], [source["feed_host"]])
    if feed_url is None:
        raise FeedError("Feed URL must be HTTPS and match its configured feed host.")
    if not isinstance(source["article_hosts"], list) or not source["article_hosts"]:
        raise FeedError("article_hosts must be a non-empty list.")
    if any(not isinstance(host, str) or not host.strip() for host in source["article_hosts"]):
        raise FeedError("article_hosts contains an invalid host.")
    if not isinstance(source.get("terms_url"), str) or urllib.parse.urlsplit(source["terms_url"]).scheme != "https":
        raise FeedError("terms_url must use HTTPS.")
    result = dict(source)
    result["feed_url"] = feed_url
    return result


def load_sources(path: Path) -> list[dict]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise FeedError(f"Cannot read source registry: {type(exc).__name__}") from exc
    if not isinstance(document, dict) or document.get("schema_version") != 1:
        raise FeedError("Unsupported or malformed source registry.")
    entries = document.get("sources")
    if not isinstance(entries, list):
        raise FeedError("Source registry must contain a sources list.")
    sources = [validate_source(entry) for entry in entries]
    ids = [source["source_id"] for source in sources]
    if len(ids) != len(set(ids)):
        raise FeedError("Source registry contains duplicate source_id values.")
    return sources


def _retry_delay(error: Exception, attempt: int) -> float:
    if isinstance(error, urllib.error.HTTPError):
        retry_after = error.headers.get("Retry-After") if error.headers else None
        if retry_after:
            try:
                return min(30.0, max(0.0, float(retry_after)))
            except ValueError:
                try:
                    parsed = email.utils.parsedate_to_datetime(retry_after)
                    return min(30.0, max(0.0, (parsed - utc_now()).total_seconds()))
                except (TypeError, ValueError, OverflowError):
                    pass
    return min(8.0, 0.5 * (2**attempt))


def _is_retryable(error: Exception) -> bool:
    if isinstance(error, urllib.error.HTTPError):
        return error.code == 429 or 500 <= error.code <= 599
    return isinstance(error, (urllib.error.URLError, TimeoutError, OSError))


def download_feed(
    source: dict,
    *,
    timeout: float = 15.0,
    retries: int = 2,
    max_bytes: int = MAX_FEED_BYTES,
    opener: Callable = urllib.request.urlopen,
    sleep: Callable[[float], None] = time.sleep,
) -> bytes:
    validated = validate_source(source)
    if timeout <= 0 or timeout > 60:
        raise FeedError("timeout must be greater than 0 and at most 60 seconds.")
    if retries < 0 or retries > 5:
        raise FeedError("retries must be between 0 and 5.")
    if max_bytes < 1 or max_bytes > MAX_FEED_BYTES:
        raise FeedError(f"max_bytes must be between 1 and {MAX_FEED_BYTES}.")
    request = urllib.request.Request(
        validated["feed_url"],
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml",
        },
        method="GET",
    )
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with opener(request, timeout=timeout) as response:
                final_url = response.geturl()
                if _safe_https_url(final_url, [validated["feed_host"]]) is None:
                    raise FeedError("Feed redirected outside its configured HTTPS host.")
                content_type = response.headers.get_content_type().lower()
                if content_type not in {
                    "application/rss+xml", "application/atom+xml", "application/xml",
                    "text/xml", "application/rdf+xml",
                }:
                    raise FeedError(f"Unexpected feed content type: {content_type}")
                payload = response.read(max_bytes + 1)
                if len(payload) > max_bytes:
                    raise FeedError(f"Feed exceeds the {max_bytes}-byte response limit.")
                if not payload.strip():
                    raise FeedError("Feed response is empty.")
                return payload
        except FeedError:
            raise
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt >= retries or not _is_retryable(exc):
                break
            sleep(_retry_delay(exc, attempt))
    if isinstance(last_error, urllib.error.HTTPError):
        raise FeedError(f"Feed request failed with HTTP {last_error.code}.") from last_error
    raise FeedError(
        f"Feed request failed: {type(last_error).__name__ if last_error else 'unknown error'}."
    ) from last_error


def parse_feed(
    payload: bytes,
    source: dict,
    *,
    retrieved_at: datetime | None = None,
    max_items: int = MAX_ITEMS_PER_SOURCE,
) -> list[dict]:
    validated = validate_source(source)
    if not isinstance(payload, bytes) or len(payload) > MAX_FEED_BYTES:
        raise FeedError("Feed payload must be bytes within the configured size limit.")
    if max_items < 1 or max_items > MAX_ITEMS_PER_SOURCE:
        raise FeedError(f"max_items must be between 1 and {MAX_ITEMS_PER_SOURCE}.")
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        raise FeedError("Feed XML is malformed.") from exc
    if _local_name(root.tag) not in {"rss", "feed", "rdf"}:
        raise FeedError("Unsupported feed document root.")
    retrieved = iso_utc(retrieved_at)
    items: list[dict] = []
    seen: set[str] = set()
    for element in root.iter():
        if _local_name(element.tag) not in {"item", "entry"}:
            continue
        title = _clean_title(_child_text(element, {"title"}))
        raw_link = _child_text(element, {"link"})
        link = _safe_https_url(raw_link, validated["article_hosts"])
        if not title or not link or link in seen:
            continue
        seen.add(link)
        raw_date = _child_text(element, {"pubdate", "published", "updated", "date", "issued"})
        published = _parse_date(raw_date)
        item_id = hashlib.sha256(link.encode("utf-8")).hexdigest()
        items.append({
            "item_id": item_id,
            "source_id": validated["source_id"],
            "publisher": validated["publisher"],
            "attribution": validated["attribution"],
            "title": title,
            "url": link,
            "published_at": published,
            "retrieved_at": retrieved,
            "language": validated["language"],
            "verification_state": "unreviewed_public_link",
            "content_kind": "headline_link",
        })
        if len(items) >= max_items:
            break
    return items


def _load_existing(path: Path) -> dict:
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError) as exc:
        raise FeedError(
            f"Cannot safely read existing news cache ({type(exc).__name__}); refusing to replace it."
        ) from exc
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise FeedError("Existing news cache is invalid JSON; refusing to replace it.") from exc
    if not isinstance(value, dict) or value.get("schema_version") != 1:
        raise FeedError("Existing news cache has an unsupported schema; refusing to replace it.")
    items = value.get("items", [])
    if not isinstance(items, list):
        raise FeedError("Existing news cache has a malformed items list; refusing to replace it.")
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict) or not isinstance(item.get("item_id"), str) or not item["item_id"]:
            raise FeedError(
                f"Existing news cache item {index} is malformed; refusing to replace the cache."
            )
        also_listed_by = item.get("also_listed_by", [])
        if not isinstance(also_listed_by, list) or any(
            not isinstance(entry, dict)
            or not isinstance(entry.get("source_id"), str)
            or not isinstance(entry.get("publisher"), str)
            for entry in also_listed_by
        ):
            raise FeedError(
                f"Existing news cache item {index} has malformed secondary-source metadata; "
                "refusing to replace the cache."
            )
    return value


def _atomic_json_write(path: Path, document: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(document, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_name, path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except OSError:
            pass
        raise


def refresh_news_cache(
    sources: list[dict],
    output_path: Path,
    *,
    timeout: float = 15.0,
    retries: int = 2,
    max_items: int = MAX_ITEMS_PER_SOURCE,
    opener: Callable = urllib.request.urlopen,
    sleep: Callable[[float], None] = time.sleep,
    now: datetime | None = None,
) -> dict:
    if max_items < 1 or max_items > MAX_ITEMS_PER_SOURCE:
        raise FeedError(f"max_items must be between 1 and {MAX_ITEMS_PER_SOURCE}.")
    timestamp = iso_utc(now)
    previous = _load_existing(output_path)
    old_items = previous.get("items", []) if isinstance(previous.get("items", []), list) else []
    by_id = {
        item.get("item_id"): item
        for item in old_items
        if isinstance(item, dict) and item.get("item_id")
    }
    health: list[dict] = []
    success_count = 0

    for raw_source in sources:
        source = validate_source(raw_source)
        if not source["enabled"]:
            health.append({
                "source_id": source["source_id"], "publisher": source["publisher"],
                "status": "disabled", "checked_at": timestamp,
                "error": source.get("disabled_reason"),
            })
            continue
        try:
            payload = download_feed(
                source, timeout=timeout, retries=retries, opener=opener, sleep=sleep
            )
            parsed_items = parse_feed(
                payload, source, retrieved_at=now, max_items=max_items
            )
            for item in parsed_items:
                existing = by_id.get(item["item_id"])
                if existing is None:
                    item["also_listed_by"] = []
                    by_id[item["item_id"]] = item
                else:
                    listed_by = existing.setdefault("also_listed_by", [])
                    source_reference = {
                        "source_id": item["source_id"],
                        "publisher": item["publisher"],
                    }
                    if source_reference not in listed_by and existing.get("source_id") != item["source_id"]:
                        listed_by.append(source_reference)
            success_count += 1
            health.append({
                "source_id": source["source_id"], "publisher": source["publisher"],
                "status": "ok", "checked_at": timestamp,
                "items_received": len(parsed_items), "error": None,
            })
        except FeedError as exc:
            LOGGER.warning("News source %s failed: %s", source["source_id"], exc)
            health.append({
                "source_id": source["source_id"], "publisher": source["publisher"],
                "status": "error", "checked_at": timestamp, "error": str(exc),
            })

    items = sorted(
        by_id.values(),
        key=lambda item: (item.get("published_at") or "", item.get("retrieved_at") or ""),
        reverse=True,
    )
    document = {
        "schema_version": 1,
        "generated_at": timestamp,
        "last_successful_refresh_at": timestamp if success_count else previous.get("last_successful_refresh_at"),
        "status": "fresh" if success_count else ("stale" if items else "unavailable"),
        "source_success_count": success_count,
        "source_count": len(sources),
        "items": items[: max(1, max_items * max(1, len(sources)))],
        "sources": health,
        "notice": "Public headline links are unreviewed context, not verified findings. Open the original publisher for full reporting.",
    }
    _atomic_json_write(output_path, document)
    return document


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=Path("data/reference/news_sources.json"))
    parser.add_argument("--output", type=Path, default=Path("output/news_feed.json"))
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--max-items", type=int, default=MAX_ITEMS_PER_SOURCE)
    parser.add_argument("--log-level", choices=("DEBUG", "INFO", "WARNING", "ERROR"), default="INFO")
    args = parser.parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level), format="%(levelname)s %(message)s"
    )
    if args.timeout <= 0 or args.timeout > 60:
        parser.error("--timeout must be greater than 0 and at most 60 seconds.")
    if args.retries < 0 or args.retries > 5:
        parser.error("--retries must be between 0 and 5.")
    if args.max_items < 1 or args.max_items > MAX_ITEMS_PER_SOURCE:
        parser.error(f"--max-items must be between 1 and {MAX_ITEMS_PER_SOURCE}.")
    try:
        sources = load_sources(args.sources)
        result = refresh_news_cache(
            sources, args.output, timeout=args.timeout,
            retries=args.retries, max_items=args.max_items,
        )
    except (FeedError, OSError, ValueError) as exc:
        LOGGER.error("%s", exc)
        return 2
    print(f"News cache status: {result['status']}")
    print(f"Sources checked: {result['source_count']}; successful: {result['source_success_count']}")
    print(f"Headline links cached: {len(result['items'])}")
    print(f"Output: {args.output}")
    return 0 if result["source_success_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
