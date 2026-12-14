"""Thai font management, OpenType validation, and vertical metrics calibration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil
from fontTools.ttLib import TTFont

from astroneer_thai.config import FontMetricsConfig, ProjectConfig


class FontError(RuntimeError):
    """Raised when a font asset fails Thai glyph or OpenType shaping checks."""


UFONT_MAPPING: tuple[tuple[str, str], ...] = (
    ("light", "NDAstroneer-Light_V2.ufont"),
    ("regular", "NDAstroneer-Regular_V2.ufont"),
    ("bold", "NDAstroneer-Bold_V2.ufont"),
    ("fallback", "DroidSansFallback.ufont"),
)

# Default UMG TextBlock (/Engine/EngineFonts/Roboto, RobotoTiny) and Slate fallback fonts.
ENGINE_FONT_MAPPING: tuple[tuple[str, str], ...] = (
    ("light", "Engine/Content/EngineFonts/Faces/RobotoLight.ufont"),
    ("regular", "Engine/Content/EngineFonts/Faces/RobotoRegular.ufont"),
    ("bold", "Engine/Content/EngineFonts/Faces/RobotoBold.ufont"),
    ("regular", "Engine/Content/EngineFonts/Faces/RobotoItalic.ufont"),
    ("bold", "Engine/Content/EngineFonts/Faces/RobotoBoldItalic.ufont"),
    ("light", "Engine/Content/EngineFonts/Faces/RobotoTiny.ufont"),
    ("fallback", "Engine/Content/EngineFonts/Faces/DroidSansFallback.ufont"),
    ("light", "Engine/Content/Slate/Fonts/Roboto-Light.ttf"),
    ("regular", "Engine/Content/Slate/Fonts/Roboto-Regular.ttf"),
    ("bold", "Engine/Content/Slate/Fonts/Roboto-Bold.ttf"),
    ("regular", "Engine/Content/Slate/Fonts/Roboto-Italic.ttf"),
    ("bold", "Engine/Content/Slate/Fonts/Roboto-BoldItalic.ttf"),
    ("fallback", "Engine/Content/Slate/Fonts/DroidSansFallback.ttf"),
)

_THAI_UNASSIGNED = frozenset({0x0E3B, 0x0E3C, 0x0E3D, 0x0E3E})


def thai_assigned_codepoints() -> list[int]:
    """Return all assigned Unicode Thai codepoints in U+0E01..U+0E5B."""
    return [cp for cp in range(0x0E01, 0x0E5C) if cp not in _THAI_UNASSIGNED]


@dataclass(frozen=True)
class FontAuditReport:
    """Inspection report for a TTF/ufont payload."""

    path: Path
    family_name: str
    missing_thai_codepoints: list[int]
    has_gpos: bool
    has_gsub: bool
    units_per_em: int
    hhea_ascent: int
    hhea_descent: int
    line_gap: int


def audit_font_file(font_path: Path) -> FontAuditReport:
    """Verify Thai Unicode coverage and OpenType GPOS/GSUB tables on a font file."""
    tt = TTFont(font_path)
    try:
        cmap = tt.getBestCmap() or {}
        missing = [cp for cp in thai_assigned_codepoints() if cp not in cmap]
        name_table = tt["name"]
        family_name = name_table.getDebugName(1) or font_path.stem
        hhea = tt["hhea"]
        return FontAuditReport(
            path=font_path,
            family_name=family_name,
            missing_thai_codepoints=missing,
            has_gpos="GPOS" in tt,
            has_gsub="GSUB" in tt,
            units_per_em=int(tt["head"].unitsPerEm),
            hhea_ascent=int(hhea.ascent),
            hhea_descent=int(hhea.descent),
            line_gap=int(hhea.lineGap),
        )
    finally:
        tt.close()


def _assert_font_valid(report: FontAuditReport) -> None:
    if report.missing_thai_codepoints:
        missing_hex = ", ".join(hex(cp) for cp in report.missing_thai_codepoints[:8])
        raise FontError(f"{report.path.name} missing Thai glyphs: {missing_hex}")
    if not (report.has_gpos and report.has_gsub):
        raise FontError(
            f"{report.path.name} missing OpenType shaping tables "
            f"(GPOS={report.has_gpos}, GSUB={report.has_gsub})"
        )


def _calibrate_and_save(src: Path, dst: Path, metrics: FontMetricsConfig) -> None:
    if not metrics.enabled:
        shutil.copy2(src, dst)
        return

    tt = TTFont(src)
    try:
        hhea = tt["hhea"]
        os2 = tt["OS/2"]
        new_ascent = round(hhea.ascent * metrics.ascent_scale)
        new_descent = round(hhea.descent * metrics.descent_scale)
        hhea.ascent = new_ascent
        hhea.descent = new_descent
        hhea.lineGap = metrics.line_gap

        os2.sTypoAscender = round(os2.sTypoAscender * metrics.ascent_scale)
        os2.sTypoDescender = round(os2.sTypoDescender * metrics.descent_scale)
        os2.sTypoLineGap = metrics.line_gap
        os2.usWinAscent = max(0, new_ascent)
        os2.usWinDescent = abs(new_descent)
        tt.save(dst)
    finally:
        tt.close()


def _build_role_payloads(
    cfg: ProjectConfig,
    mapping: tuple[tuple[str, str], ...],
    base_dir: Path,
) -> list[Path]:
    """Calibrate, validate, and copy role fonts according to a relative-path mapping."""
    spec = cfg.active_font_spec
    if not spec.license_path.exists():
        raise FontError(f"Font license missing: {spec.license_path}")

    source_map = spec.role_paths()
    built_by_role: dict[str, Path] = {}
    outputs: list[Path] = []
    for role, rel_target in mapping:
        dst = base_dir / rel_target
        dst.parent.mkdir(parents=True, exist_ok=True)
        if role in built_by_role:
            shutil.copy2(built_by_role[role], dst)
        else:
            src = source_map[role]
            if not src.exists():
                raise FontError(f"Source font missing for {role}: {src}")
            _calibrate_and_save(src, dst, cfg.font_metrics)
            report = audit_font_file(dst)
            _assert_font_valid(report)
            built_by_role[role] = dst
        outputs.append(dst)
    return outputs


def prepare_ufont_payloads(cfg: ProjectConfig, output_dir: Path) -> list[Path]:
    """Build and validate all four game Runtime Font Face (.ufont) files."""
    return _build_role_payloads(cfg, UFONT_MAPPING, output_dir)


def prepare_engine_font_payloads(cfg: ProjectConfig, stage_dir: Path) -> list[Path]:
    """Build and validate UE4 default EngineFonts (.ufont) and Slate (.ttf) payloads."""
    return _build_role_payloads(cfg, ENGINE_FONT_MAPPING, stage_dir)
