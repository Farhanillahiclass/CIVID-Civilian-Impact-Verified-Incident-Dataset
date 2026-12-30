#!/usr/bin/env python3
"""Fail-closed guard for the retired legacy detailed export pipeline.

The former builder combined phase-level event, person, leader and media records
into broad exports. Those outputs are outside CIVID's aggregate-only public
research boundary. This command intentionally writes nothing.
"""
from __future__ import annotations

import argparse
import sys


MESSAGE = (
    "Legacy detailed exports are disabled. This command does not read source "
    "tables or write files. Use the approved country/year aggregate workflow "
    "after source, licence, schema and overlap review. Existing historical "
    "export files are not modified by this guard."
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(f"[BLOCKED] {MESSAGE}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
