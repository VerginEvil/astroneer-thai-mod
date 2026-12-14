from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import pytest

from astroneer_thai.catalog import (
    CatalogEntry,
    NamespaceCatalog,
    extract_catalog,
    load_catalog,
    save_catalog,
    sync_catalog,
)
from astroneer_thai.config import load_config
from astroneer_thai.locres import LocresDocument, LocresEntry, StringTableEntry, parse_locres
from astroneer_thai.pak import PakReader
from astroneer_thai.qa import validate_catalog


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _make_doc(items: list[tuple[str, str, str]]) -> LocresDocument:
    entries = []
    strings = []
    for idx, (ns, key, text) in enumerate(items):
        entries.append(
            LocresEntry(
                namespace_hash=idx + 1,
                namespace=ns,
                key_hash=idx + 100,
                key=key,
                source_hash=idx + 1000,
                string_index=idx,
                text=text,
                string_index_table_offset=0,
            )
        )
        strings.append(StringTableEntry(text=text, ref_count=1, is_utf16=not text.isascii()))
    ns_count = len({ns for ns, _, _ in items})
    return LocresDocument(
        version=3,
        localized_key_count=len(entries),
        namespace_count=ns_count,
        entries=tuple(entries),
        strings=tuple(strings),
        raw_entry_table=b"",
    )


def test_extract_catalog_splits_95_namespaces_and_preserves_existing(tmp_path: Path) -> None:
    base_cfg = load_config(PROJECT_ROOT / "config.toml")
    if not base_cfg.base_pak_path.exists():
        pytest.skip("Base Pak not available on this host")

    cfg = replace(base_cfg, translations_dir=tmp_path / "translations")
    with PakReader(cfg.base_pak_path) as pak:
        base_doc = parse_locres(pak.read_file(cfg.source_locres_pak_path))

    # Pre-seed a PoC catalog entry and verify extract_catalog preserves it
    seed_entry = next(e for e in base_doc.entries if e.namespace == "GameMenu")
    save_catalog(
        cfg.translations_dir,
        {
            seed_entry.namespace: NamespaceCatalog(
                namespace=seed_entry.namespace,
                entries=[
                    CatalogEntry(
                        key=seed_entry.key,
                        source=seed_entry.text,
                        target="เมนูหลักที่แปลแล้ว",
                        status="reviewed",
                    )
                ],
            )
        },
    )

    report = extract_catalog(base_doc, cfg.translations_dir)
    assert report.total_keys == 6450
    assert report.namespace_count == 95
    assert (cfg.translations_dir / "__default__.json").exists()
    assert (cfg.translations_dir / "GameMenu.json").exists()

    loaded = load_catalog(cfg.translations_dir)
    assert len(loaded) == 95
    total_loaded = sum(len(ns_cat.entries) for ns_cat in loaded.values())
    assert total_loaded == 6450

    preserved = next(e for e in loaded[seed_entry.namespace].entries if e.key == seed_entry.key)
    assert preserved.target == "เมนูหลักที่แปลแล้ว"
    assert preserved.status == "reviewed"


def test_qa_gate_blocks_broken_placeholders_tags_newlines_and_missing_keys(tmp_path: Path) -> None:
    base_cfg = load_config(PROJECT_ROOT / "config.toml")
    doc = _make_doc(
        [
            ("GameMenu", "Prompt", "Press {0} to mine {itemName}"),
            ("Missions", "Obj", "Go to <exo_request_module>\nSecond line"),
            ("GameMenu", "Short", "Play"),
        ]
    )
    catalog = {
        "GameMenu": NamespaceCatalog(
            namespace="GameMenu",
            entries=[
                CatalogEntry(
                    key="Prompt",
                    source="Press {0} to mine {itemName}",
                    target="กด {1} เพื่อขุด",  # wrong & missing placeholder
                    status="draft",
                ),
                CatalogEntry(
                    key="Short",
                    source="Play",
                    target="เริ่มเล่นเกมสำรวจอวกาศทันที",  # long warning (>1.6x)
                    status="draft",
                ),
            ],
        ),
        "Missions": NamespaceCatalog(
            namespace="Missions",
            entries=[
                CatalogEntry(
                    key="Obj",
                    source="Go to <exo_request_module>\nSecond line",
                    target="ไปที่โมดูลคำขอ บรรทัดเดียว",  # missing <exo_request_module> and \n
                    status="draft",
                ),
            ],
        ),
    }

    result = validate_catalog(catalog, doc, base_cfg.qa)
    assert not result.ok
    codes = {err.code for err in result.errors}
    assert "PLACEHOLDER_MISMATCH" in codes
    assert "TAG_MISMATCH" in codes
    assert "NEWLINE_MISMATCH" in codes
    assert any(w.code == "LENGTH_OVERFLOW" for w in result.warnings)

    # Missing key detection
    incomplete_catalog = {
        "GameMenu": NamespaceCatalog(
            namespace="GameMenu",
            entries=[catalog["GameMenu"].entries[0]],
        ),
        "Missions": catalog["Missions"],
    }
    res_missing = validate_catalog(incomplete_catalog, doc, base_cfg.qa)
    assert any(err.code == "MISSING_KEY" for err in res_missing.errors)

    # Valid translations pass cleanly
    valid_catalog = {
        "GameMenu": NamespaceCatalog(
            namespace="GameMenu",
            entries=[
                CatalogEntry(
                    key="Prompt",
                    source="Press {0} to mine {itemName}",
                    target="กด {0} เพื่อขุด {itemName}",
                    status="reviewed",
                ),
                CatalogEntry(
                    key="Short",
                    source="Play",
                    target="เล่น",
                    status="reviewed",
                ),
            ],
        ),
        "Missions": NamespaceCatalog(
            namespace="Missions",
            entries=[
                CatalogEntry(
                    key="Obj",
                    source="Go to <exo_request_module>\nSecond line",
                    target="ไปที่ <exo_request_module>\nบรรทัดที่สอง",
                    status="reviewed",
                ),
            ],
        ),
    }
    res_ok = validate_catalog(valid_catalog, doc, base_cfg.qa)
    assert res_ok.ok
    assert res_ok.errors == []


def test_patch_diff_sync_preserves_translations_and_flags_changes(tmp_path: Path) -> None:
    trans_dir = tmp_path / "translations"
    old_doc = _make_doc(
        [
            ("GameMenu", "Play", "Play"),
            ("GameMenu", "Settings", "Settings"),
            ("GameMenu", "OldKey", "Removed text"),
        ]
    )
    extract_catalog(old_doc, trans_dir)
    cat = load_catalog(trans_dir)
    cat["GameMenu"].entries[0] = CatalogEntry("Play", "Play", "เล่น", "reviewed")
    cat["GameMenu"].entries[1] = CatalogEntry("Settings", "Settings", "ตั้งค่า", "draft")
    save_catalog(trans_dir, cat)

    new_doc = _make_doc(
        [
            ("GameMenu", "Play", "Play"),  # unchanged
            ("GameMenu", "Settings", "Game Settings"),  # changed source
            ("GameMenu", "Quit", "Quit"),  # new key
        ]
    )
    sync_report = sync_catalog(new_doc, trans_dir)

    assert sync_report.added == 1
    assert sync_report.source_changed == 1
    assert sync_report.removed == 1
    assert ("GameMenu", "OldKey") in sync_report.removed_keys

    updated = load_catalog(trans_dir)["GameMenu"].by_key()
    assert updated["Play"].target == "เล่น"
    assert updated["Play"].status == "reviewed"
    assert updated["Settings"].source == "Game Settings"
    assert updated["Settings"].target == "ตั้งค่า"  # preserved!
    assert updated["Settings"].needs_review is True
    assert updated["Settings"].previous_source == "Settings"
    assert updated["Quit"].status == "todo"
    assert updated["Quit"].target == ""
