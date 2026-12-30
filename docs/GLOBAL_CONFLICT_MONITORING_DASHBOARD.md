# Global Conflict Context & Humanitarian Monitoring

**Status:** design specification; implementation is not yet released.  
**Purpose:** educational and humanitarian research using public sources.  
**Model:** frequently refreshed public information, aggregate-first mapping and explicit evidence status.

## Product scope

This dashboard extension is inspired by the supplied world-map and news-site references. It will provide a global research view without presenting itself as complete, instant or authoritative.

### World map
- Use country boundaries and ISO 3166-1 alpha-3 identifiers.
- Render only reviewed, publication-approved country/year or country/period aggregate indicators.
- Display indicator, unit, period, source, methodology and last-updated timestamp.
- Missing values remain missing; never convert them to zero or infer them from news volume.
- No incident pins, exact coordinates, routes, tactical movement, animated front lines or operational overlays.
- If no approved aggregate is available, show an explicit unavailable state.

### Live public news
- Refresh public headlines on a configurable schedule and link to original publishers.
- Show publisher, publication time, retrieval time, broad region/country tag when explicitly supported, and freshness state.
- Deduplicate canonical URLs; handle stale caches, provider failures and malformed feed entries.
- Treat headlines and automated topic labels as unverified context, not confirmed findings.
- Do not republish full articles, scrape comments, collect social profiles or ingest private material.
- Keep news-link cache records separate from CIVID research datasets and aggregate export pipelines.

### Humanitarian updates and research briefs

Country/region briefs may summarize documented background, high-level chronology, displacement, food security, health, education, shelter and other civilian-impact indicators where definitions, dates and source methodology are clear. Include source disagreement, uncertainty, coverage gaps and links to original publications.

Do not create person-level victim records, event-by-event incident logs, precise location lists, tactical timelines or inferred responsibility claims.

### Institutions and public figures

Provide institutional context and carefully sourced public-role or policy summaries. Do not create personal dossiers, tracking features, personal contact/location details, targeting profiles, or galleries of leaders, alleged perpetrators or victims.

### Images

Use original interface graphics, neutral maps, licensed institutional marks and non-graphic explanatory imagery. The reference screenshots do not grant rights to third-party assets. Do not embed graphic victim imagery or unlicensed article thumbnails; link to the publisher's own page.

## Candidate public sources

These are candidates for review, not approved integrations:

| Source | Potential use | Required checks |
|---|---|---|
| GDELT DOC API | Public news discovery | Current API behaviour, limits, terms, attribution, caching and reliability |
| Official RSS/Atom feeds | Publisher headlines and timestamps | Each publisher's feed terms, attribution and canonical URLs |
| UN OCHA / ReliefWeb | Humanitarian reports and situation updates | API/feed rules, reuse terms, dates and attribution |
| UNHCR public statistics | Country/period displacement context | Exact lineage, definitions, licensing and compatible periods |
| UCDP | Conflict research and safe aggregate indicators | Dataset granularity, API terms, methodology and safe transformation |
| ACLED | Potential reviewed aggregate research | Access requirements, credentials, terms and redistribution rights; never assume a free unrestricted API |
| World Bank WDI / UN SDG | Country-level context indicators | Existing CIVID source, licence, schema and publication review gates |

A source's presence in this table is not approval. Never expose API secrets in browser code, Git, logs or public workflow output. Credentialed sources must use server-side environment variables; no-key operation should remain functional.

## Proposed architecture

1. **Adapters:** isolated API/RSS adapters with endpoint allowlists, timeouts, response-size bounds and retry limits.
2. **Normalization:** canonical URL, publisher, timestamps, language, broad geography and deduplication key.
3. **Validation:** strict schemas; reject personal/victim fields, precise coordinates, operational details and unsupported claims.
4. **Cache/API:** server-side cache and read-only dashboard API; no provider secrets in frontend JavaScript.
5. **UI:** map, live briefing, country/region briefs, filters, source details, freshness labels and accessible error/empty states.
6. **Governance:** source review, licence note, methodology, update cadence and explicit approval state for every map indicator.

The current product is a static HTML dashboard with Python data tooling. A live feed requires a server-side component; do not simulate it with hard-coded headlines or browser-side secret keys. Choose the smallest backend only after checking deployment and dependency constraints.

## Minimum data contracts

News-link cache (separate from research observations):
- source_id, publisher, title, canonical_url
- published_at (nullable), retrieved_at
- language (nullable), country_iso3 or broad region (nullable)
- verification_state (for example, unreviewed_link)

Approved map observation:
- country_iso3, indicator_id, period, value (nullable), unit
- source_id, source_url, methodology_ref, review_status
- approved_at (nullable)

Do not add incident IDs, victim identities, exact coordinates, personal image URLs, weapons, tactics or movement fields to public contracts.

## Refresh and reliability

- Use conservative configurable refresh intervals; do not promise second-by-second coverage.
- Respect source rate limits, terms and access rules.
- Show publication time separately from retrieval and last-check times.
- Keep last-known-good cache entries when providers fail, clearly marked stale.
- Never invent missing fields or values.
- Log provider errors without secrets or unnecessary raw payloads.
- Make the dashboard usable when individual providers are unavailable.

## Interface direction

Use a dark navy/charcoal research layout with restrained cyan/blue accents. The map can occupy the main workspace, with a collapsible country panel and separate news briefing. Include country/region/topic search, source/date/language filters, freshness labels, original-source links, keyboard-accessible map alternatives, a tabular country view, mobile responsiveness and reduced-motion support.

Avoid sensational casualty counters, animated attack markers, unqualified threat scores and graphic imagery.

## Educational-use disclaimer

> CIVID is an educational and humanitarian research project. Public news links and automated summaries may be incomplete, delayed, disputed or incorrect. A headline is not a verified finding. Map values are displayed only when supported by reviewed, documented country-level aggregate sources. This dashboard is not an emergency service, official casualty register, security warning system or independent source of truth. Consult original publishers and humanitarian agencies, check dates and methodology, and do not rely on this dashboard for safety-critical decisions.

## Delivery milestones

1. Establish the source registry, schemas, cache contract and synthetic tests.
2. Implement public RSS/API news discovery with deduplication, freshness and source attribution.
3. Add a server-side read-only feed endpoint with bounded caching and provider failure handling.
4. Add a country-level map only after an aggregate dataset passes source, licence, schema, methodology and human publication review.
5. Build cited country/region research briefs and historical trends from approved sources.
6. Complete security, privacy, accessibility, rate-limit, documentation and end-to-end testing.

## Acceptance criteria

- No fabricated headlines, map values or country coverage.
- News links point to original publishers and remain distinct from verified research data.
- Every map value has a reviewed source, licence, methodology, period and approval state.
- Missing values, stale data and provider failures are visible and tested.
- Secrets never reach the browser or Git history.
- Existing aggregate-only publication gates remain unchanged.
- Documentation does not claim completeness or guaranteed real-time coverage.
