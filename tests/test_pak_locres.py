from __future__ import annotations

import hashlib
from pathlib import Path
import pytest

from astroneer_thai.config import load_config
from astroneer_thai.locres import LocresDocument, compile_locres, parse_locres
from astroneer_thai.pak import PakReader


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCRES_V3_MAGIC = bytes.fromhex("0e147475674a03fc4a15909dc3377f1b")


def test_pak_reader_extracts_english_locres_read_only() -> None:
    cfg = load_config(PROJECT_ROOT / "config.toml")
    if not cfg.base_pak_path.exists():
        pytest.skip("Base Pak not available on this host")

    stat_before = cfg.base_pak_path.stat()
    with PakReader(cfg.base_pak_path) as pak:
        assert pak.version == 11
        assert pak.mount_point == "../../../"
        data = pak.read_file("Astro/Content/Localization/Game/en/Game.locres")

    stat_after = cfg.base_pak_path.stat()
    assert stat_before.st_mtime_ns == stat_after.st_mtime_ns
    assert stat_before.st_size == stat_after.st_size
    assert data[:16] == LOCRES_V3_MAGIC
    assert data[16] == 3
    assert len(data) == 646271


def _load_real_en_locres() -> bytes:
    cfg = load_config(PROJECT_ROOT / "config.toml")
    if not cfg.base_pak_path.exists():
        pytest.skip("Base Pak not available on this host")
    with PakReader(cfg.base_pak_path) as pak:
        return pak.read_file(cfg.source_locres_pak_path)


def test_locres_v3_roundtrip_unmodified_is_byte_exact() -> None:
    raw = _load_real_en_locres()
    doc = parse_locres(raw)
    assert isinstance(doc, LocresDocument)
    assert len(doc.entries) == 6450
    assert doc.namespace_count == 95

    rebuilt = compile_locres(doc)
    assert hashlib.sha256(rebuilt).hexdigest() == hashlib.sha256(raw).hexdigest()


def test_locres_v3_hash_preserving_thai_utf16_compilation() -> None:
    raw = _load_real_en_locres()
    doc = parse_locres(raw)

    # Pick first two entries (both share ' + ') plus a GameMenu entry
    e0, e1 = doc.entries[0], doc.entries[1]
    menu_entries = [e for e in doc.entries if e.namespace == "GameMenu"]
    assert menu_entries

    overrides = {
        (e0.namespace, e0.key): "เกมใหม่ — น้ำ",
        (e1.namespace, e1.key): "ที่ตั้ง • พื้นที่",
        (menu_entries[0].namespace, menu_entries[0].key): "ตั้งค่า",
    }
    compiled = compile_locres(doc, overrides)
    reparsed = parse_locres(compiled)

    assert len(reparsed.entries) == len(doc.entries)
    assert reparsed.namespace_count == doc.namespace_count

    for orig, new in zip(doc.entries, reparsed.entries, strict=True):
        assert orig.namespace_hash == new.namespace_hash
        assert orig.namespace == new.namespace
        assert orig.key_hash == new.key_hash
        assert orig.key == new.key
        assert orig.source_hash == new.source_hash
        expected = overrides.get((orig.namespace, orig.key), orig.text)
        assert new.text == expected

    # Verify ref_count consistency in string table
    assert sum(s.ref_count for s in reparsed.strings) == len(reparsed.entries)
