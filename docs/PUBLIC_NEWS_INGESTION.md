# Public news ingestion

**Status:** first ingestion milestone; server API and dashboard integration are separate milestones.

## What it does

`scripts/fetch_public_news.py` reads the controlled source registry at `data/reference/news_sources.json`, fetches enabled RSS/Atom feeds over HTTPS, and writes a small JSON cache. It stores only publisher-attributed headline links and timestamps. It does not download article bodies, images, comments or social profiles, and it does not create CIVID impact observations.

News records use `verification_state=unreviewed_public_link`. A headline is not a verified finding and automated topic matching must not be treated as confirmation.

## Source enablement and terms

Every source must have:
- A fixed HTTPS feed endpoint and exact feed host.
- An allowlist of article hosts.
- Publisher attribution and terms URL.
- `reuse_policy=headline_link_only`.
- A documented decision to enable or disable the feed.

The initial registry enables UN News only. Al Jazeera English and BBC World are present but disabled until their current feed and reuse terms are reviewed. BBC's published terms distinguish personal from business use; do not enable its feed for this public project without appropriate permission. The source registry is a configuration file, not proof that a publisher has granted a licence.

## Run locally

From the repository root:

```bash
python scripts/fetch_public_news.py --help
python scripts/fetch_public_news.py
```

Defaults:
- Feed timeout: 15 seconds.
- Retries: 2 for HTTP 429/5xx and transient network failures.
- Response limit: 2 MiB per feed.
- Maximum parsed items: 100 per source.
- Cache: `output/news_feed.json`.

The output directory is generated content. Do not commit live feed responses unless a separate review explicitly approves doing so. The intended production deployment will store cache data outside Git and expose it through a read-only API.

## Cache states

- `fresh`: at least one enabled source was fetched successfully during this refresh.
- `stale`: no enabled source succeeded, but previous cached items remain available.
- `unavailable`: no enabled source succeeded and no previous items exist.

Each source reports `ok`, `error` or `disabled`, plus its check timestamp. Publication time is separate from retrieval time. Missing publication dates remain null.

## Security and reliability

- HTTPS only; feed redirects must remain on the configured feed host.
- Article links must use an explicitly allowed HTTPS publisher host.
- Userinfo, nonstandard ports, unsafe schemes and unapproved hosts are rejected.
- XML response size is bounded before parsing; malformed XML is rejected.
- Only headline, source attribution, canonical link and timestamps are retained.
- Transient failures use bounded retries and backoff; permanent 4xx errors are not retried.
- Cache writes are atomic. Failed refreshes preserve last-known-good items and mark the cache stale.
- The read-only API rejects malformed cache item/source structures before serving them; the scheduled worker logs unexpected refresh failures and remains alive for its next interval. Worker start/stop lifecycle misuse is detected and covered by regression tests.
- No API key is required for the enabled feed. Future credentialed providers must use server-side environment variables, never browser code or Git.

## Tests

```bash
python -m unittest tests.test_public_news -v
python -m unittest discover -s tests -v
python -m compileall -q scripts tests
python -m ruff check --select E4,E7,E9,F scripts tests
```

Tests use synthetic RSS/Atom XML and mocked HTTP responses. They do not depend on live publisher availability.


## Read-only API and briefing page

Start the combined local dashboard/API server:

```bash
python scripts/serve_public_news.py
```

Open `http://127.0.0.1:8765/`. The page is served from `output/news.html` and calls the API on the same origin, so no browser CORS exception is needed.

### Endpoints

- `GET /` or `GET /news`: responsive public-news briefing page.
- `GET /api/news`: publisher-attributed headline links.
- `GET /api/health`: cache freshness and provider health summary.

News endpoint query parameters:
- `q`: case-insensitive search over title, publisher and source ID.
- `source`: exact source ID or publisher filter.
- `limit`: 1–100; defaults to 50.
- `offset`: 0–100000; defaults to 0.

The dashboard refreshes its display every five minutes. The server refresh worker fetches enabled feeds immediately at startup and then at a configurable interval (default 1800 seconds). Disable scheduled fetching with `--no-auto-refresh` if an external scheduler is used.

### Local operation

```bash
python scripts/serve_public_news.py --help
python scripts/serve_public_news.py --host 127.0.0.1 --port 8765 --refresh-interval 1800
python -m unittest tests.test_public_news_api -v
```

The server binds to `127.0.0.1` by default and exposes only GET routes. It has no write API, upload endpoint, account system or browser-side publisher credentials. Keep it local for development. A public deployment must use a production WSGI/ASGI server or managed service behind TLS, authentication/rate controls appropriate to the deployment, and a trusted reverse proxy; do not expose Python's development HTTP server directly to the public internet. The built-in server is a local integration and demonstration service, not a hardened internet-facing deployment.
