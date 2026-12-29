#!/usr/bin/env python3
"""CIVID dataset validator (standard-library only).

Checks every phase's tables for structural integrity:
- required headers present
- duplicate primary keys (within table and, for events/sources, across all phases)
- foreign-key integrity (event->source, person->event, media->event/source)
- controlled-vocabulary compliance (verification_status, confidence_level, victim_role)
- whitespace, date-format, and numeric-field issues

Exit code 0 = no errors (warnings allowed); 1 = at least one error.
Run:  python scripts/validate_dataset.py
"""
from __future__ import annotations
import csv
import os
import re
import sys
from datetime import datetime

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(REPO, "data")
PHASES = ["phase1_palestine", "phase2_sudan", "phase3_iran", "phase4_additional"]

VS_ENUM = {"verified", "estimated", "unverified", "disputed"}
CONF_ENUM = {"high", "medium", "low"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

EVENTS_HEADER = ["record_id", "legacy_record_id", "phase", "country", "conflict_name", "event_id",
                 "event_date", "location", "location_type", "source_id", "fatalities", "injuries",
                 "missing", "arrests", "detention", "verification_status", "confidence_level", "notes"]
SOURCES_HEADER = ["source_id", "source_name", "source_url", "source_type", "source_date",
                  "citation_text", "reliability_score"]
PERSONS_HEADER = ["record_id", "legacy_record_id", "event_id", "victim_name", "victim_alias",
                  "victim_age", "victim_age_group", "victim_gender", "victim_role", "occupation",
                  "doctor_flag", "nurse_flag", "medic_flag", "teacher_flag", "journalist_flag",
                  "student_flag", "child_flag", "adult_flag", "civilian_flag", "combatant_flag",
                  "leader_flag", "commander_flag", "organization_affiliation", "arrests", "detention",
                  "image_available", "image_url", "image_source", "image_license", "image_caption",
                  "media_warning", "verification_status", "notes", "is_famous", "fame_reason",
                  "summary_brief", "death_context", "verified_by", "news_headline", "news_summary",
                  "news_source_url", "news_date", "news_category"]
ENTITIES_HEADER = ["entity_id", "phase", "entity_name", "entity_type", "aka", "role_category",
                   "country", "organization_type", "related_event_id", "source_id",
                   "verification_status", "confidence_level", "notes"]

errors: list[str] = []
warnings: list[str] = []


def load(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def load_headers(path: str) -> set[str]:
    """Return CSV column names even when the file contains only a header row."""
    if not os.path.isfile(path):
        return set()
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        return set(next(reader, []))


def load_roles() -> set[str]:
    rows = load(os.path.join(DATA, "reference", "roles.csv"))
    return {r["role_label"] for r in rows} if rows else set()


def check_whitespace(rows, fields, label):
    for i, row in enumerate(rows, start=2):
        for f in fields:
            v = row.get(f)
            if v is not None and v != v.strip():
                warnings.append(f"{label} row {i}: field '{f}' has surrounding whitespace: {v!r}")


def check_dupes(rows, key, label, seen_global=None):
    seen = {}
    for i, row in enumerate(rows, start=2):
        v = (row.get(key) or "").strip()
        if not v:
            continue
        if v in seen:
            errors.append(f"{label}: duplicate {key}='{v}' (rows {seen[v]} and {i})")
        seen[v] = i
        if seen_global is not None:
            if v in seen_global:
                errors.append(f"GLOBAL: duplicate {key}='{v}' ({seen_global[v]} and {label} row {i})")
            else:
                seen_global[v] = f"{label} row {i}"


def reference_is_missing(value: str | None, valid_ids: set[str]) -> bool:
    """Return True only for a non-blank reference absent from the target IDs."""
    normalized = (value or "").strip()
    return bool(normalized) and normalized not in valid_ids


def main() -> int:
    roles = load_roles()
    if not roles:
        warnings.append("reference/roles.csv missing or empty; victim_role vocab not checked.")

    # event_id is unique PER PHASE; the global key is (phase, event_id).
    # source_id must be globally unique.
    global_source_ids: dict[str, str] = {}

    if not os.path.isdir(DATA):
        errors.append("data/ directory is missing.")

    for phase in PHASES:
        pdir = os.path.join(DATA, phase)
        if not os.path.isdir(pdir):
            errors.append(f"Required phase directory is missing: data/{phase}/")
            continue
        for required_file in ("events.csv", "sources.csv", "persons.csv"):
            required_path = os.path.join(pdir, required_file)
            if not os.path.isfile(required_path):
                errors.append(f"Required file is missing: data/{phase}/{required_file}")
        events = load(os.path.join(pdir, "events.csv"))
        persons = load(os.path.join(pdir, "persons.csv"))
        sources = load(os.path.join(pdir, "sources.csv"))
        media = load(os.path.join(pdir, "media.csv"))
        famous = load(os.path.join(pdir, "famous_victims.csv"))
        news = load(os.path.join(pdir, "news_intelligence.csv"))
        dmeta = load(os.path.join(pdir, "dashboard_metadata.csv"))

        # Header checks must also run for header-only CSV files (zero data rows).
        events_path = os.path.join(pdir, "events.csv")
        sources_path = os.path.join(pdir, "sources.csv")
        event_headers = load_headers(events_path)
        source_headers = load_headers(sources_path)
        persons_headers = load_headers(os.path.join(pdir, "persons.csv"))
        entities_headers = load_headers(os.path.join(pdir, "entities.csv"))
        if os.path.isfile(events_path) and not set(EVENTS_HEADER).issubset(event_headers):
            errors.append(f"{phase}/events.csv missing columns: {set(EVENTS_HEADER) - event_headers}")
        if os.path.isfile(sources_path) and not set(SOURCES_HEADER).issubset(source_headers):
            errors.append(f"{phase}/sources.csv missing columns: {set(SOURCES_HEADER) - source_headers}")
        if os.path.isfile(os.path.join(pdir, "persons.csv")) and not set(PERSONS_HEADER).issubset(persons_headers):
            errors.append(f"{phase}/persons.csv missing columns: {set(PERSONS_HEADER) - persons_headers}")
        if os.path.isfile(os.path.join(pdir, "entities.csv")) and not set(ENTITIES_HEADER).issubset(entities_headers):
            errors.append(f"{phase}/entities.csv missing columns: {set(ENTITIES_HEADER) - entities_headers}")

        # duplicates
        check_dupes(events, "event_id", f"{phase}/events")  # unique per phase
        check_dupes(events, "record_id", f"{phase}/events")
        check_dupes(sources, "source_id", f"{phase}/sources", global_source_ids)
        check_dupes(persons, "record_id", f"{phase}/persons")
        check_dupes(media, "media_id", f"{phase}/media")
        check_dupes(famous, "famous_id", f"{phase}/famous_victims")
        check_dupes(news, "news_id", f"{phase}/news_intelligence")
        check_dupes(dmeta, "meta_key", f"{phase}/dashboard_metadata")

        src_ids = {(s.get("source_id") or "").strip() for s in sources}
        evt_ids = {(e.get("event_id") or "").strip() for e in events}
        person_rec_ids = {(p.get("record_id") or "").strip() for p in persons}

        # FK + field checks on events
        for i, e in enumerate(events, start=2):
            lbl = f"{phase}/events row {i}"
            sid = (e.get("source_id") or "").strip()
            if not sid:
                warnings.append(f"{lbl}: blank source_id.")
            elif reference_is_missing(sid, src_ids):
                errors.append(f"{lbl}: source_id '{sid}' not found in {phase}/sources.csv.")
            vs = (e.get("verification_status") or "").strip()
            if vs and vs not in VS_ENUM:
                errors.append(f"{lbl}: invalid verification_status '{vs}'.")
            cf = (e.get("confidence_level") or "").strip()
            if cf and cf not in CONF_ENUM:
                errors.append(f"{lbl}: invalid confidence_level '{cf}'.")
            d = (e.get("event_date") or "").strip()
            if d:
                try:
                    if not DATE_RE.match(d):
                        raise ValueError
                    datetime.strptime(d, "%Y-%m-%d")
                except ValueError:
                    errors.append(f"{lbl}: event_date '{d}' is not a valid YYYY-MM-DD date.")
            for nf in ("fatalities", "injuries", "missing", "arrests", "detention"):
                v = (e.get(nf) or "").strip()
                if v and not v.isdigit():
                    errors.append(f"{lbl}: {nf} '{v}' is not a non-negative integer.")

        # persons FK + role vocab
        for i, p in enumerate(persons, start=2):
            lbl = f"{phase}/persons row {i}"
            eid = (p.get("event_id") or "").strip()
            if reference_is_missing(eid, evt_ids):
                errors.append(f"{lbl}: event_id '{eid}' not found in {phase}/events.csv.")
            role = (p.get("victim_role") or "").strip()
            if roles and role and role not in roles:
                errors.append(f"{lbl}: victim_role '{role}' not in controlled vocabulary.")

        # media FK
        for i, m in enumerate(media, start=2):
            lbl = f"{phase}/media row {i}"
            eid = (m.get("event_id") or "").strip()
            if reference_is_missing(eid, evt_ids):
                errors.append(f"{lbl}: event_id '{eid}' not found in {phase}/events.csv.")
            msid = (m.get("source_id") or "").strip()
            if reference_is_missing(msid, src_ids):
                errors.append(f"{lbl}: source_id '{msid}' not found in {phase}/sources.csv.")

        # famous_victims FK + required provenance (only enforced when rows exist)
        for i, f in enumerate(famous, start=2):
            lbl = f"{phase}/famous_victims row {i}"
            eid = (f.get("event_id") or "").strip()
            if reference_is_missing(eid, evt_ids):
                errors.append(f"{lbl}: event_id '{eid}' not found in {phase}/events.csv.")
            pr = (f.get("person_record_id") or "").strip()
            if reference_is_missing(pr, person_rec_ids):
                errors.append(f"{lbl}: person_record_id '{pr}' not found in {phase}/persons.csv.")
            fsid = (f.get("source_id") or "").strip()
            if reference_is_missing(fsid, src_ids):
                errors.append(f"{lbl}: source_id '{fsid}' not found in {phase}/sources.csv.")
            if not (f.get("citation_text") or "").strip() or not (f.get("verified_by") or "").strip():
                errors.append(f"{lbl}: famous victim row missing required citation_text and/or verified_by.")
            role = (f.get("victim_role") or "").strip()
            if roles and role and role not in roles:
                errors.append(f"{lbl}: victim_role '{role}' not in controlled vocabulary.")

        # news_intelligence FK + required provenance (only enforced when rows exist)
        for i, n in enumerate(news, start=2):
            lbl = f"{phase}/news_intelligence row {i}"
            nsrc = (n.get("source_id") or "").strip()
            if reference_is_missing(nsrc, src_ids):
                errors.append(f"{lbl}: source_id '{nsrc}' not found in {phase}/sources.csv.")
            scope = (n.get("event_or_person_scope") or "").strip()
            if scope:
                if scope.startswith("EVT-") and reference_is_missing(scope, evt_ids):
                    errors.append(f"{lbl}: event_or_person_scope '{scope}' not found in {phase}/events.csv.")
                elif scope.isdigit() and reference_is_missing(scope, person_rec_ids):
                    errors.append(f"{lbl}: event_or_person_scope '{scope}' not found in {phase}/persons.csv.")
            if not (n.get("citation_text") or "").strip() or not (n.get("verified_by") or "").strip():
                errors.append(f"{lbl}: news row missing required citation_text and/or verified_by.")
            cat = (n.get("news_category") or "").strip()
            if cat and cat not in {"casualties", "child impact", "medical workers", "leaders", "arrests", "humanitarian update"}:
                errors.append(f"{lbl}: news_category '{cat}' not in allowed set.")

        check_whitespace(events, EVENTS_HEADER, f"{phase}/events")

    # ---- cross-phase leaders table (data/leaders.csv) ----
    leaders_path = os.path.join(DATA, "leaders.csv")
    if os.path.exists(leaders_path):
        leaders = load(leaders_path)
        LEADER_REQUIRED = ["leader_id", "phase", "country", "leader_name", "role",
                           "organization", "citation_text", "verified_by",
                           "verification_status", "confidence_level"]
        if leaders and not set(LEADER_REQUIRED).issubset(leaders[0].keys()):
            errors.append(f"leaders.csv missing columns: {set(LEADER_REQUIRED) - set(leaders[0].keys())}")
        check_dupes(leaders, "leader_id", "leaders")
        valid_roles = {"political leader", "military commander", "local commander",
                       "government official", "armed group leader", "other"}
        for i, r in enumerate(leaders, start=2):
            lbl = f"leaders row {i}"
            if (r.get("role") or "").strip() not in valid_roles:
                errors.append(f"{lbl}: role '{r.get('role')}' not in allowed set.")
            if (r.get("verification_status") or "").strip() not in VS_ENUM:
                errors.append(f"{lbl}: invalid verification_status '{r.get('verification_status')}'.")
            if (r.get("confidence_level") or "").strip() not in CONF_ENUM:
                errors.append(f"{lbl}: invalid confidence_level '{r.get('confidence_level')}'.")
            if not (r.get("citation_text") or "").strip() or not (r.get("verified_by") or "").strip():
                errors.append(f"{lbl}: missing required citation_text and/or verified_by.")
            d = (r.get("death_date") or "").strip()
            if d and not DATE_RE.match(d):
                errors.append(f"{lbl}: death_date '{d}' not YYYY-MM-DD.")
            ph = (r.get("phase") or "").strip()
            if ph and ph not in PHASES:
                warnings.append(f"{lbl}: phase '{ph}' is not a known phase; review linkage.")

    print("=" * 60)
    print("CIVID dataset validation")
    print("=" * 60)
    for w in warnings:
        print(f"  [WARN]  {w}")
    for e in errors:
        print(f"  [ERROR] {e}")
    print("-" * 60)
    print(f"  {len(warnings)} warning(s), {len(errors)} error(s)")
    print("=" * 60)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
