from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import subprocess
import pytest

from astroneer_thai.catalog import (
    catalog_to_translation_map,
    compute_catalog_stats,
    load_catalog,
)
from astroneer_thai.config import load_config
from astroneer_thai.fonts import ENGINE_FONT_MAPPING, audit_font_file
from astroneer_thai.locres import parse_locres
from astroneer_thai.packager import build_patch_pak
from astroneer_thai.pak import PakReader
from astroneer_thai.qa import validate_catalog


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_release_catalog_100_percent_and_pak_roundtrip(tmp_path: Path) -> None:
    base_cfg = load_config(PROJECT_ROOT / "config.toml")
    if not base_cfg.base_pak_path.exists():
        pytest.skip("Base Pak not available on this host")

    catalog = load_catalog(base_cfg.translations_dir)
    stats = compute_catalog_stats(catalog)
    assert len(catalog) == 95
    assert stats.total == 6450
    assert stats.todo == 0
    assert stats.needs_review == 0
    assert stats.reviewed == 6450

    with PakReader(base_cfg.base_pak_path) as pak:
        base_doc = parse_locres(pak.read_file(base_cfg.source_locres_pak_path))

    strict_qa = replace(base_cfg.qa, allow_untranslated_in_build=False)
    qa_report = validate_catalog(catalog, base_doc, strict_qa)
    assert qa_report.ok, f"QA Gate failed: {qa_report.errors[:5]}"

    cfg = replace(base_cfg, build_dir=tmp_path / "build", dist_dir=tmp_path / "dist")
    translations = catalog_to_translation_map(catalog)
    pak_path = build_patch_pak(cfg, base_doc, translations)
    assert pak_path.name == "000-AstroneerThai-1.0.0_P.pak"

    unpack_dir = tmp_path / "unpacked"
    subprocess.run(
        [str(cfg.repak_path), "unpack", "--output", str(unpack_dir), str(pak_path)],
        check=True,
        capture_output=True,
    )

    meta = json.loads((unpack_dir / "metadata.json").read_text(encoding="utf-8"))
    assert meta["schema_version"] == 2
    assert meta["mod_id"] == "AstroneerThai"
    assert meta["version"] == "1.0.0"

    compiled = parse_locres((unpack_dir / cfg.target_locres_pak_path).read_bytes())
    assert len(compiled.entries) == 6450
    assert compiled.namespace_count == 95
    for orig, new in zip(base_doc.entries, compiled.entries, strict=True):
        assert orig.namespace_hash == new.namespace_hash
        assert orig.key_hash == new.key_hash
        assert orig.source_hash == new.source_hash
        expected = translations.get((orig.namespace, orig.key), orig.text)
        assert new.text == expected

    for ufont in (
        "NDAstroneer-Light_V2.ufont",
        "NDAstroneer-Regular_V2.ufont",
        "NDAstroneer-Bold_V2.ufont",
        "DroidSansFallback.ufont",
    ):
        rep = audit_font_file(unpack_dir / cfg.font_target_dir / ufont)
        assert rep.missing_thai_codepoints == []
        assert rep.has_gpos is True
        assert rep.has_gsub is True

    for _, rel_engine_font in ENGINE_FONT_MAPPING:
        rep = audit_font_file(unpack_dir / rel_engine_font)
        assert rep.missing_thai_codepoints == []
        assert rep.has_gpos is True
        assert rep.has_gsub is True
