"""Namespace Translation Catalog persistence, stats, and non-destructive Patch Diff Sync."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Mapping

from astroneer_thai.locres import LocresDocument


VALID_STATUSES = ("todo", "draft", "reviewed")


@dataclass(frozen=True)
class CatalogEntry:
    """Single translatable key entry inside a namespace JSON file."""

    key: str
    source: str
    target: str = ""
    status: str = "todo"
    needs_review: bool = False
    previous_source: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Serialize entry cleanly, omitting default optional flags."""
        data: dict[str, object] = {
            "key": self.key,
            "source": self.source,
            "target": self.target,
            "status": self.status,
        }
        if self.needs_review:
            data["needs_review"] = True
        if self.previous_source is not None:
            data["previous_source"] = self.previous_source
        return data

    @classmethod
    def from_dict(cls, raw: Mapping[str, object]) -> CatalogEntry:
        """Deserialize entry from JSON mapping."""
        status = str(raw.get("status", "todo"))
        if status not in VALID_STATUSES:
            raise ValueError(f"Invalid catalog status {status!r}")
        prev = raw.get("previous_source")
        return cls(
            key=str(raw["key"]),
            source=str(raw["source"]),
            target=str(raw.get("target", "")),
            status=status,
            needs_review=bool(raw.get("needs_review", False)),
            previous_source=str(prev) if prev is not None else None,
        )


@dataclass
class NamespaceCatalog:
    """All translation entries belonging to a single Localization Namespace."""

    namespace: str
    entries: list[CatalogEntry]

    def by_key(self) -> dict[str, CatalogEntry]:
        """Index entries by key for O(1) lookup."""
        return {e.key: e for e in self.entries}

    def update_entry(self, key: str, target: str, status: str) -> bool:
        """Update target and status for a key, returning True if anything changed."""
        for idx, entry in enumerate(self.entries):
            if entry.key != key:
                continue
            if entry.target == target and entry.status == status:
                return False
            self.entries[idx] = CatalogEntry(
                key=entry.key,
                source=entry.source,
                target=target,
                status=status,
                needs_review=False if status == "reviewed" else entry.needs_review,
                previous_source=None if status == "reviewed" else entry.previous_source,
            )
            return True
        raise KeyError(f"Unknown key {key!r} in namespace {self.namespace!r}")


@dataclass(frozen=True)
class SyncReport:
    """Summary of an extraction or game-update diff sync."""

    total_keys: int
    namespace_count: int
    added: int
    preserved: int
    source_changed: int
    removed: int
    removed_keys: tuple[tuple[str, str], ...]
    removed_details: tuple[dict[str, str], ...] = ()


@dataclass(frozen=True)
class CatalogStats:
    """Progress counts across the catalog."""

    total: int
    todo: int
    draft: int
    reviewed: int
    needs_review: int
    translated: int


def namespace_filename(namespace: str) -> str:
    """Map a UE4 namespace name to a safe, deterministic JSON filename."""
    if namespace == "":
        return "__default__.json"
    safe = namespace.replace("/", "_").replace("\\", "_").replace(":", "_")
    return f"{safe}.json"


def load_catalog(translations_dir: Path) -> dict[str, NamespaceCatalog]:
    """Load all namespace JSON files from translations_dir."""
    if not translations_dir.exists():
        return {}
    catalog: dict[str, NamespaceCatalog] = {}
    for path in sorted(translations_dir.glob("*.json")):
        if path.name.startswith("_") and path.name != "__default__.json":
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        ns = str(payload["namespace"])
        entries = [CatalogEntry.from_dict(item) for item in payload["entries"]]
        catalog[ns] = NamespaceCatalog(namespace=ns, entries=entries)
    return catalog


def save_catalog(
    translations_dir: Path,
    catalog: Mapping[str, NamespaceCatalog],
) -> None:
    """Write every namespace catalog to deterministic indented UTF-8 JSON."""
    translations_dir.mkdir(parents=True, exist_ok=True)
    expected_files: set[str] = set()
    for ns in sorted(catalog.keys()):
        ns_cat = catalog[ns]
        filename = namespace_filename(ns)
        expected_files.add(filename)
        payload = {
            "namespace": ns_cat.namespace,
            "entries": [entry.to_dict() for entry in ns_cat.entries],
        }
        out_path = translations_dir / filename
        out_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    for existing in translations_dir.glob("*.json"):
        if existing.name.startswith("_") and existing.name != "__default__.json":
            continue
        if existing.name not in expected_files:
            existing.unlink()


def sync_catalog(doc: LocresDocument, translations_dir: Path) -> SyncReport:
    """Extract or diff-sync doc entries into translations_dir without losing translations."""
    existing = load_catalog(translations_dir)
    existing_by_pair: dict[tuple[str, str], CatalogEntry] = {
        (ns, entry.key): entry
        for ns, ns_cat in existing.items()
        for entry in ns_cat.entries
    }

    grouped: dict[str, list[CatalogEntry]] = {}
    seen_pairs: set[tuple[str, str]] = set()
    added = 0
    preserved = 0
    source_changed = 0

    for loc_entry in doc.entries:
        pair = (loc_entry.namespace, loc_entry.key)
        seen_pairs.add(pair)
        old = existing_by_pair.get(pair)
        if old is None:
            new_entry = CatalogEntry(
                key=loc_entry.key,
                source=loc_entry.text,
                target="",
                status="todo",
            )
            added += 1
        elif old.source == loc_entry.text:
            new_entry = old
            preserved += 1
        else:
            new_status = "todo" if old.status == "todo" and not old.target else "draft"
            new_entry = CatalogEntry(
                key=loc_entry.key,
                source=loc_entry.text,
                target=old.target,
                status=new_status,
                needs_review=True,
                previous_source=old.source,
            )
            source_changed += 1
        grouped.setdefault(loc_entry.namespace, []).append(new_entry)

    removed_pairs = sorted(set(existing_by_pair.keys()) - seen_pairs)
    removed_details = tuple(
        {
            "namespace": ns,
            "key": key,
            "source": existing_by_pair[(ns, key)].source,
            "target": existing_by_pair[(ns, key)].target,
            "status": existing_by_pair[(ns, key)].status,
        }
        for ns, key in removed_pairs
    )

    new_catalog = {
        ns: NamespaceCatalog(namespace=ns, entries=entries)
        for ns, entries in grouped.items()
    }
    save_catalog(translations_dir, new_catalog)

    return SyncReport(
        total_keys=len(doc.entries),
        namespace_count=len(new_catalog),
        added=added,
        preserved=preserved,
        source_changed=source_changed,
        removed=len(removed_pairs),
        removed_keys=tuple(removed_pairs),
        removed_details=removed_details,
    )


def extract_catalog(doc: LocresDocument, translations_dir: Path) -> SyncReport:
    """Alias for non-destructive extraction into the Namespace Translation Catalog."""
    return sync_catalog(doc, translations_dir)


def catalog_to_translation_map(
    catalog: Mapping[str, NamespaceCatalog],
) -> dict[tuple[str, str], str]:
    """Build (namespace, key) -> target map for non-empty translations."""
    mapping: dict[tuple[str, str], str] = {}
    for ns, ns_cat in catalog.items():
        for entry in ns_cat.entries:
            if entry.target != "":
                mapping[(ns, entry.key)] = entry.target
    return mapping


def compute_catalog_stats(catalog: Mapping[str, NamespaceCatalog]) -> CatalogStats:
    """Compute translation status breakdown across all namespaces."""
    total = todo = draft = reviewed = needs_review = translated = 0
    for ns_cat in catalog.values():
        for entry in ns_cat.entries:
            total += 1
            if entry.status == "todo":
                todo += 1
            elif entry.status == "draft":
                draft += 1
            elif entry.status == "reviewed":
                reviewed += 1
            if entry.needs_review:
                needs_review += 1
            if entry.target != "":
                translated += 1
    return CatalogStats(
        total=total,
        todo=todo,
        draft=draft,
        reviewed=reviewed,
        needs_review=needs_review,
        translated=translated,
    )
