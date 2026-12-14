from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import subprocess
import pytest
from fontTools.ttLib import TTFont

from astroneer_thai.config import load_config
from astroneer_thai.deploy import clean_paks, deploy_pak
from astroneer_thai.fonts import ENGINE_FONT_MAPPING, audit_font_file, thai_assigned_codepoints
from astroneer_thai.locres import parse_locres
from astroneer_thai.packager import build_patch_pak
from astroneer_thai.pak import PakReader


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_build_patch_pak_and_unpack_verify_seam(tmp_path: Path) -> None:
    base_cfg = load_config(PROJECT_ROOT / "config.toml")
    if not base_cfg.base_pak_path.exists():
        pytest.skip("Base Pak not available on this host")

    cfg = replace(
        base_cfg,
        build_dir=tmp_path / "build",
        dist_dir=tmp_path / "dist",
    )
    overrides = {
        ("GameMenu", "Play"): "เล่นเกม",
        ("GameMenu", "Settings"): "ตั้งค่า",
        ("", "TestWater"): "น้ำ ที่ตั้ง พื้นที่",
    }

    with PakReader(cfg.base_pak_path) as pak:
        base_doc = parse_locres(pak.read_file(cfg.source_locres_pak_path))

    # Pick an actual existing GameMenu key dynamically for guaranteed presence
    menu_entry = next(e for e in base_doc.entries if e.namespace == "GameMenu")
    overrides[(menu_entry.namespace, menu_entry.key)] = "เมนูหลักภาษาไทย — น้ำ"

    pak_path = build_patch_pak(cfg, base_doc, overrides)
    assert pak_path.name == cfg.mod.pak_filename
    assert pak_path.exists()

    # Verify via our PakReader AND repak unpack
    unpack_dir = tmp_path / "unpacked"
    subprocess.run(
        [str(cfg.repak_path), "unpack", "--output", str(unpack_dir), str(pak_path)],
        check=True,
        capture_output=True,
    )

    meta = json.loads((unpack_dir / "metadata.json").read_text(encoding="utf-8"))
    assert meta["schema_version"] == 2
    assert meta["mod_id"] == "AstroneerThai"
    assert meta["version"] == cfg.mod.version

    compiled_locres = parse_locres(
        (unpack_dir / cfg.target_locres_pak_path).read_bytes()
    )
    assert len(compiled_locres.entries) == len(base_doc.entries)
    matched = next(
        e for e in compiled_locres.entries
        if (e.namespace, e.key) == (menu_entry.namespace, menu_entry.key)
    )
    assert matched.text == "เมนูหลักภาษาไทย — น้ำ"

    expected_ufonts = [
        "NDAstroneer-Light_V2.ufont",
        "NDAstroneer-Regular_V2.ufont",
        "NDAstroneer-Bold_V2.ufont",
        "DroidSansFallback.ufont",
    ]
    required_thai = set(thai_assigned_codepoints())
    for ufont in expected_ufonts:
        uf_path = unpack_dir / cfg.font_target_dir / ufont
        assert uf_path.exists(), f"Missing {ufont} in unpacked _P.pak"
        report = audit_font_file(uf_path)
        assert report.missing_thai_codepoints == []
        assert report.has_gpos is True
        assert report.has_gsub is True
        tt = TTFont(uf_path)
        assert required_thai.issubset(tt.getBestCmap().keys())

    for _, rel_engine_font in ENGINE_FONT_MAPPING:
        ef_path = unpack_dir / rel_engine_font
        assert ef_path.exists(), f"Missing {rel_engine_font} in unpacked _P.pak"
        report = audit_font_file(ef_path)
        assert report.missing_thai_codepoints == []
        assert report.has_gpos is True
        assert report.has_gsub is True


def test_deploy_and_clean_only_manage_mod_pak(tmp_path: Path) -> None:
    base_cfg = load_config(PROJECT_ROOT / "config.toml")
    fake_paks = tmp_path / "GamePaks"
    fake_paks.mkdir()
    base_pak = fake_paks / "pakchunk0-WindowsNoEditor.pak"
    other_mod = fake_paks / "999-OtherMod-1.0.0_P.pak"
    base_pak.write_bytes(b"BASE")
    other_mod.write_bytes(b"OTHER")

    fake_dist = tmp_path / "dist"
    fake_dist.mkdir()
    built_pak = fake_dist / base_cfg.mod.pak_filename
    built_pak.write_bytes(b"THAI_MOD")

    cfg = replace(base_cfg, game_paks_dir=fake_paks, dist_dir=fake_dist)

    deployed = deploy_pak(cfg, built_pak)
    assert deployed.exists()
    assert deployed.read_bytes() == b"THAI_MOD"
    assert base_pak.read_bytes() == b"BASE"
    assert other_mod.read_bytes() == b"OTHER"

    removed = clean_paks(cfg)
    assert removed == [deployed]
    assert not deployed.exists()
    assert base_pak.exists()
    assert other_mod.exists()
