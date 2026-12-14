from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path
import subprocess
import pytest

from astroneer_thai.catalog import CatalogEntry, NamespaceCatalog, load_catalog, save_catalog
from astroneer_thai.config import FontMetricsConfig, load_config
from astroneer_thai.csv_bridge import CsvImportError, export_csv, import_csv
from astroneer_thai.fonts import ENGINE_FONT_MAPPING, audit_font_file
from astroneer_thai.locres import LocresDocument, LocresEntry, StringTableEntry
from astroneer_thai.packager import build_patch_pak


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_csv_export_import_round_trip_multiline_and_rejects_tampered_source(tmp_path: Path) -> None:
    trans_dir = tmp_path / "translations"
    save_catalog(
        trans_dir,
        {
            "GameMenu": NamespaceCatalog(
                namespace="GameMenu",
                entries=[
                    CatalogEntry("Play", "Play", "เล่น", "reviewed"),
                    CatalogEntry("Multi", "Line 1, A\nLine 2 \"B\"", "", "todo"),
                ],
            ),
            "Items": NamespaceCatalog(
                namespace="Items",
                entries=[CatalogEntry("Resin", "Resin", "เรซิน", "draft")],
            ),
        },
    )

    csv_path = tmp_path / "review.csv"
    count = export_csv(trans_dir, csv_path, namespaces=["GameMenu"], statuses=["todo", "reviewed"])
    assert count == 2
    raw_bytes = csv_path.read_bytes()
    assert raw_bytes.startswith(b"\xef\xbb\xbf")

    # Edit row 2 in CSV with multiline Thai + commas
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2
    rows[1]["target"] = "บรรทัด 1, ก\nบรรทัด 2 \"ข\""
    rows[1]["status"] = "reviewed"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    updated = import_csv(trans_dir, csv_path)
    assert updated == 1
    reloaded = load_catalog(trans_dir)
    assert reloaded["GameMenu"].by_key()["Multi"].target == "บรรทัด 1, ก\nบรรทัด 2 \"ข\""
    assert reloaded["GameMenu"].by_key()["Multi"].status == "reviewed"
    # Items untouched
    assert reloaded["Items"].by_key()["Resin"].target == "เรซิน"

    # Tampered source must fail cleanly without mutating catalog
    rows[0]["source"] = "Tampered English"
    tampered_csv = tmp_path / "tampered.csv"
    with tampered_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    with pytest.raises(CsvImportError, match="source mismatch"):
        import_csv(trans_dir, tampered_csv)


def test_font_switcher_kanit_and_metrics_calibration_seam(tmp_path: Path) -> None:
    base_cfg = load_config(PROJECT_ROOT / "config.toml")
    cfg = replace(
        base_cfg,
        active_font_family="kanit",
        font_metrics=FontMetricsConfig(
            enabled=True,
            ascent_scale=1.1,
            descent_scale=1.0,
            line_gap=20,
        ),
        build_dir=tmp_path / "build",
        dist_dir=tmp_path / "dist",
    )

    doc = LocresDocument(
        version=3,
        localized_key_count=1,
        namespace_count=1,
        entries=(
            LocresEntry(
                namespace_hash=1,
                namespace="GameMenu",
                key_hash=2,
                key="Play",
                source_hash=3,
                string_index=0,
                text="Play",
                string_index_table_offset=12,
            ),
        ),
        strings=(StringTableEntry("Play", 1, False),),
        raw_entry_table=bytes(16),  # dummy table with space at offset 12..16
    )

    pak_path = build_patch_pak(cfg, doc, {("GameMenu", "Play"): "เล่น"})
    unpack_dir = tmp_path / "unpacked"
    subprocess.run(
        [str(cfg.repak_path), "unpack", "--output", str(unpack_dir), str(pak_path)],
        check=True,
        capture_output=True,
    )

    for ufont in (
        "NDAstroneer-Light_V2.ufont",
        "NDAstroneer-Regular_V2.ufont",
        "NDAstroneer-Bold_V2.ufont",
        "DroidSansFallback.ufont",
    ):
        report = audit_font_file(unpack_dir / cfg.font_target_dir / ufont)
        assert report.family_name.startswith("Kanit")
        assert report.missing_thai_codepoints == []
        assert report.has_gpos is True
        assert report.has_gsub is True
        assert report.hhea_ascent == round(1100 * 1.1)
        assert report.line_gap == 20

    for _, rel_engine_font in ENGINE_FONT_MAPPING:
        report = audit_font_file(unpack_dir / rel_engine_font)
        assert report.family_name.startswith("Kanit")
        assert report.missing_thai_codepoints == []
        assert report.has_gpos is True
        assert report.has_gsub is True
        assert report.hhea_ascent == round(1100 * 1.1)
        assert report.line_gap == 20

    # Verify down-scaling also updates usWinAscent cleanly
    from fontTools.ttLib import TTFont
    from astroneer_thai.fonts import prepare_ufont_payloads

    down_cfg = replace(
        cfg,
        font_metrics=FontMetricsConfig(enabled=True, ascent_scale=0.9, descent_scale=1.0, line_gap=0),
    )
    down_dir = tmp_path / "down_fonts"
    prepare_ufont_payloads(down_cfg, down_dir)
    tt_down = TTFont(down_dir / "NDAstroneer-Regular_V2.ufont")
    try:
        assert tt_down["hhea"].ascent == round(1100 * 0.9)
        assert tt_down["OS/2"].usWinAscent == round(1100 * 0.9)
    finally:
        tt_down.close()
