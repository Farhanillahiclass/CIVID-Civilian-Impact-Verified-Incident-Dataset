#!/usr/bin/env python3
"""Flag risky aggregate schema field names without reading data values."""
from __future__ import annotations

import re
from collections.abc import Iterable

PERSONAL_OR_LOCATION_PARTS = (
    "email", "phone", "telephone", "person_name", "full_name",
    "person_id", "patient_id", "victim_id", "respondent_id",
    "username", "user_handle", "social_media", "street_address",
    "exact_location", "latitude", "longitude", "coordinate", "gps",
    "geopoint", "passport", "national_id", "individual_id",
)
EVENT_LEVEL_FIELDS = {
    "event_id", "incident_id", "record_id", "case_id",
    "event_date", "incident_date", "event_timestamp", "incident_timestamp",
    "event_type", "incident_type", "attack_id", "battle_id",
    "event_year", "event_month", "event_day",
}
UNSTRUCTURED_TEXT_PARTS = (
    "description", "details", "narrative", "notes", "comment",
    "message", "text", "content", "summary", "remarks",
)
ORIGIN_COUNTRY_FIELDS = {
    "country_of_origin", "country_of_origin_iso", "origin_country",
    "origin_country_iso3",
}
ASYLUM_COUNTRY_FIELDS = {
    "country_of_asylum", "country_of_asylum_iso", "asylum_country",
    "asylum_country_iso3",
}
SUBNATIONAL_PARTS = (
    "province", "district", "municipality", "settlement",
    "admin1", "admin2", "subnational", "camp",
)


def normalise_column(value: object) -> str:
    """Normalise a column label for conservative name-only screening."""
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def _contains_field_term(name: str, term: str) -> bool:
    """Match a complete underscore-delimited field segment, not a substring."""
    return f"_{term}_" in f"_{name}_"


def audit_aggregate_column_names(columns: Iterable[object]) -> list[str]:
    """Return deterministic warnings for field names outside national aggregates.

    A clean result does not prove that rows are aggregated, non-sensitive,
    accurate, licensed or suitable for publication.
    """
    if isinstance(columns, (str, bytes)):
        return ["columns_metadata_invalid: expected a list of field names"]
    try:
        values = list(columns)
    except TypeError:
        return ["columns_metadata_invalid: expected an iterable of field names"]
    if not values or any(not isinstance(value, str) or not value.strip() for value in values):
        return ["columns_metadata_invalid: expected non-empty string field names"]
    names = [normalise_column(value) for value in values]

    warnings: list[str] = []
    for name in names:
        if any(_contains_field_term(name, part) for part in PERSONAL_OR_LOCATION_PARTS):
            warnings.append(f"personal_or_precise_location_field: {name}")
        if name in EVENT_LEVEL_FIELDS or any(
            _contains_field_term(name, field) for field in EVENT_LEVEL_FIELDS
        ):
            warnings.append(f"event_level_field: {name}")
        if any(_contains_field_term(name, part) for part in UNSTRUCTURED_TEXT_PARTS):
            warnings.append(f"unstructured_text_field: {name}")
        if any(_contains_field_term(name, part) for part in SUBNATIONAL_PARTS):
            warnings.append(f"subnational_field: {name}")
    origin_fields = set(names) & ORIGIN_COUNTRY_FIELDS
    asylum_fields = set(names) & ASYLUM_COUNTRY_FIELDS
    if origin_fields and asylum_fields:
        for name in sorted(origin_fields | asylum_fields):
            warnings.append(f"country_pair_field: {name}")
    return sorted(set(warnings))
