"""Configuration loader for the ASTRONEER Thai localization pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tomllib


@dataclass(frozen=True)
class FontFamilySpec:
    """Paths to a local OFL Thai font family's weights and license."""

    name: str
    license_path: Path
    light_path: Path
    regular_path: Path
    bold_path: Path
    fallback_path: Path

    def role_paths(self) -> dict[str, Path]:
        """Return ordered mapping of font role names to source TTF paths."""
        return {
            "light": self.light_path,
            "regular": self.regular_path,
            "bold": self.bold_path,
            "fallback": self.fallback_path,
        }


@dataclass(frozen=True)
class FontMetricsConfig:
    """Optional vertical metrics calibration parameters."""

    enabled: bool
    ascent_scale: float
    descent_scale: float
    line_gap: int


@dataclass(frozen=True)
class ModMetadataConfig:
    """AstroModLoader metadata and output naming configuration."""

    mod_id: str
    name: str
    author: str
    description: str
    version: str
    sync: str
    priority_prefix: str

    @property
    def pak_filename(self) -> str:
        """Return the AstroModLoader-compliant Patch Pak filename."""
        return f"{self.priority_prefix}-{self.mod_id}-{self.version}_P.pak"

    def to_metadata_dict(self) -> dict[str, object]:
        """Build AstroModLoader metadata.json schema v2 dictionary."""
        return {
            "schema_version": 2,
            "name": self.name,
            "mod_id": self.mod_id,
            "author": self.author,
            "description": self.description,
            "version": self.version,
            "sync": self.sync,
            "game_build": None,
            "dependencies": {},
            "integrator": {},
        }


@dataclass(frozen=True)
class QAConfig:
    """Pre-build translation validation rules."""

    short_label_max_source_len: int
    length_warning_ratio: float
    allow_untranslated_in_build: bool


@dataclass(frozen=True)
class ProjectConfig:
    """Resolved build configuration rooted at the repository directory."""

    root_dir: Path
    game_install_dir: Path
    base_pak_path: Path
    game_paks_dir: Path
    culture_target: str
    source_culture: str
    locres_relpath_template: str
    translations_dir: Path
    mod: ModMetadataConfig
    active_font_family: str
    font_target_dir: str
    font_metrics: FontMetricsConfig
    font_families: dict[str, FontFamilySpec]
    qa: QAConfig
    repak_path: Path
    build_dir: Path
    dist_dir: Path

    @property
    def source_locres_pak_path(self) -> str:
        """Pak-relative path to the source English Game.locres."""
        return self.locres_relpath_template.format(culture=self.source_culture)

    @property
    def target_locres_pak_path(self) -> str:
        """Pak-relative path to the target culture Game.locres."""
        return self.locres_relpath_template.format(culture=self.culture_target)

    @property
    def active_font_spec(self) -> FontFamilySpec:
        """Return the configured active font family specification."""
        if self.active_font_family not in self.font_families:
            raise KeyError(f"Unknown font family: {self.active_font_family!r}")
        return self.font_families[self.active_font_family]


def _resolve(root: Path, raw_path: str) -> Path:
    p = Path(raw_path)
    return p if p.is_absolute() else (root / p).resolve()


def load_config(config_path: Path | str = "config.toml") -> ProjectConfig:
    """Load and resolve ProjectConfig from a TOML file."""
    cfg_path = Path(config_path).resolve()
    root = cfg_path.parent
    with cfg_path.open("rb") as f:
        raw = tomllib.load(f)

    game = raw["game"]
    install_dir = Path(game["install_dir"])
    base_pak = Path(game["base_pak"])
    if not base_pak.is_absolute():
        base_pak = install_dir / base_pak
    paks_dir = Path(game["paks_dir"])
    if not paks_dir.is_absolute():
        paks_dir = install_dir / paks_dir

    loc = raw["localization"]
    mod_raw = raw["mod"]
    mod = ModMetadataConfig(
        mod_id=str(mod_raw["mod_id"]),
        name=str(mod_raw["name"]),
        author=str(mod_raw["author"]),
        description=str(mod_raw["description"]),
        version=str(mod_raw["version"]),
        sync=str(mod_raw["sync"]),
        priority_prefix=str(mod_raw["priority_prefix"]),
    )

    fonts_raw = raw["fonts"]
    metrics_raw = fonts_raw["metrics"]
    font_metrics = FontMetricsConfig(
        enabled=bool(metrics_raw["enabled"]),
        ascent_scale=float(metrics_raw["ascent_scale"]),
        descent_scale=float(metrics_raw["descent_scale"]),
        line_gap=int(metrics_raw["line_gap"]),
    )

    families: dict[str, FontFamilySpec] = {}
    for fam_name, fam_raw in fonts_raw["families"].items():
        families[fam_name] = FontFamilySpec(
            name=fam_name,
            license_path=_resolve(root, fam_raw["license"]),
            light_path=_resolve(root, fam_raw["light"]),
            regular_path=_resolve(root, fam_raw["regular"]),
            bold_path=_resolve(root, fam_raw["bold"]),
            fallback_path=_resolve(root, fam_raw["fallback"]),
        )

    qa_raw = raw["qa"]
    qa = QAConfig(
        short_label_max_source_len=int(qa_raw["short_label_max_source_len"]),
        length_warning_ratio=float(qa_raw["length_warning_ratio"]),
        allow_untranslated_in_build=bool(qa_raw["allow_untranslated_in_build"]),
    )

    tools_raw = raw["tools"]
    return ProjectConfig(
        root_dir=root,
        game_install_dir=install_dir,
        base_pak_path=base_pak,
        game_paks_dir=paks_dir,
        culture_target=str(loc["culture_target"]),
        source_culture=str(loc["source_culture"]),
        locres_relpath_template=str(loc["locres_relpath"]),
        translations_dir=_resolve(root, loc["translations_dir"]),
        mod=mod,
        active_font_family=str(fonts_raw["active_family"]),
        font_target_dir=str(fonts_raw["target_dir"]),
        font_metrics=font_metrics,
        font_families=families,
        qa=qa,
        repak_path=_resolve(root, tools_raw["repak_path"]),
        build_dir=_resolve(root, tools_raw["build_dir"]),
        dist_dir=_resolve(root, tools_raw["dist_dir"]),
    )
