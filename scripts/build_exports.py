#!/usr/bin/env python3
"""Retired legacy event/person export builder.

The former implementation emitted event-, person-, victim-, media- and
leader-level records. Those outputs are outside CIVID's aggregate-only public
research boundary. Existing local files are intentionally left untouched.

Use a separately reviewed aggregate-only pipeline for public research outputs.
This command now fails closed and never reads source tables or writes exports.
"""
from __future__ import annotations

import sys


def main() -> int:
    print(
        "[BLOCKED] Legacy event/person exports are disabled. "
        "No source data was read and no files were changed."
    )
    print(
        "Use only an aggregate-only export workflow after source, licence, "
        "schema, provenance and human-publication review."
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
