"""Deploy and clean only the managed Thai Patch Pak in the game's Paks directory."""

from __future__ import annotations

from pathlib import Path
import shutil

from astroneer_thai.config import ProjectConfig


def _managed_glob(cfg: ProjectConfig) -> str:
    return f"{cfg.mod.priority_prefix}-{cfg.mod.mod_id}-*_P.pak"


def clean_paks(cfg: ProjectConfig) -> list[Path]:
    """Remove only Patch Paks owned by this mod from the game's Paks directory."""
    if not cfg.game_paks_dir.exists():
        return []
    removed: list[Path] = []
    for candidate in sorted(cfg.game_paks_dir.glob(_managed_glob(cfg))):
        if candidate.is_file():
            candidate.unlink()
            removed.append(candidate)
    return removed


def deploy_pak(cfg: ProjectConfig, pak_path: Path | None = None) -> Path:
    """Install the built Patch Pak into the game's Paks directory after cleaning old builds."""
    src = pak_path or (cfg.dist_dir / cfg.mod.pak_filename)
    if not src.exists():
        raise FileNotFoundError(f"Built Patch Pak not found: {src}")
    cfg.game_paks_dir.mkdir(parents=True, exist_ok=True)
    clean_paks(cfg)
    dst = cfg.game_paks_dir / src.name
    shutil.copy2(src, dst)
    return dst
