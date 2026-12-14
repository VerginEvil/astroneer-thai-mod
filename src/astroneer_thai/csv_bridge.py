"""Lossless UTF-8 BOM CSV export and import bridge for spreadsheet translation review."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from astroneer_thai.catalog import (
    VALID_STATUSES,
    load_catalog,
    save_catalog,
)


CSV_COLUMNS = ("namespace", "key", "source", "target", "status")


class CsvImportError(ValueError):
    """Raised when imported CSV rows violate catalog key, status, or source integrity."""


def export_csv(
    translations_dir: Path,
    csv_path: Path,
    namespaces: Iterable[str] | None = None,
    statuses: Iterable[str] | None = None,
) -> int:
    """Export selected catalog entries to a UTF-8 with BOM CSV file."""
    catalog = load_catalog(translations_dir)
    ns_filter = set(namespaces) if namespaces is not None else None
    status_filter = set(statuses) if statuses is not None else None

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    exported = 0
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(CSV_COLUMNS))
        writer.writeheader()
        for ns in sorted(catalog.keys()):
            if ns_filter is not None and ns not in ns_filter:
                continue
            for entry in catalog[ns].entries:
                if status_filter is not None and entry.status not in status_filter:
                    continue
                writer.writerow(
                    {
                        "namespace": ns,
                        "key": entry.key,
                        "source": entry.source,
                        "target": entry.target,
                        "status": entry.status,
                    }
                )
                exported += 1
    return exported


def import_csv(translations_dir: Path, csv_path: Path) -> int:
    """Validate and merge edited target/status fields from a CSV back into the catalog."""
    catalog = load_catalog(translations_dir)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or not set(CSV_COLUMNS).issubset(reader.fieldnames):
            raise CsvImportError(f"CSV must contain columns {CSV_COLUMNS}")
        rows = list(reader)

    pending: dict[tuple[str, str], tuple[str, str]] = {}
    for row_num, row in enumerate(rows, start=2):
        ns = row["namespace"]
        key = row["key"]
        source = row["source"]
        target = row["target"]
        status = row["status"].strip()

        if status not in VALID_STATUSES:
            raise CsvImportError(f"Row {row_num}: invalid status {status!r}")
        if ns not in catalog:
            raise CsvImportError(f"Row {row_num}: unknown namespace {ns!r}")

        ns_map = catalog[ns].by_key()
        if key not in ns_map:
            raise CsvImportError(f"Row {row_num}: unknown key ({ns!r}, {key!r})")
        existing = ns_map[key]
        if source != existing.source:
            raise CsvImportError(
                f"Row {row_num}: source mismatch for ({ns!r}, {key!r})"
            )
        pending[(ns, key)] = (target, status)

    updated = 0
    for (ns, key), (new_target, new_status) in pending.items():
        if catalog[ns].update_entry(key, new_target, new_status):
            updated += 1

    if updated > 0:
        save_catalog(translations_dir, catalog)
    return updated
