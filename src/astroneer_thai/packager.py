"""Stage localization, font, and AstroModLoader metadata into a UE4.27 Patch Pak."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
from typing import Mapping

from astroneer_thai.config import ProjectConfig
from astroneer_thai.fonts import prepare_engine_font_payloads, prepare_ufont_payloads
from astroneer_thai.locres import LocresDocument, compile_locres


class PackagerError(RuntimeError):
    """Raised when staging or repak packaging fails."""


def build_patch_pak(
    cfg: ProjectConfig,
    base_doc: LocresDocument,
    translations: Mapping[tuple[str, str], str] | None = None,
) -> Path:
    """Compile Game.locres, bundle fonts + metadata.json, and pack a UE4.27 _P.pak."""
    if not cfg.repak_path.exists():
        raise PackagerError(f"repak executable not found at {cfg.repak_path}")

    stage_dir = cfg.build_dir / "stage"
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)

    # 1. AstroModLoader metadata.json at archive root
    meta_path = stage_dir / "metadata.json"
    meta_path.write_text(
        json.dumps(cfg.mod.to_metadata_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # 2. Compiled hash-preserving Game.locres
    locres_bytes = compile_locres(base_doc, translations)
    locres_out = stage_dir / cfg.target_locres_pak_path
    locres_out.parent.mkdir(parents=True, exist_ok=True)
    locres_out.write_bytes(locres_bytes)

    # 3. Game UI (.ufont) and UE4 default EngineFonts/Slate payloads
    prepare_ufont_payloads(cfg, stage_dir / cfg.font_target_dir)
    prepare_engine_font_payloads(cfg, stage_dir)

    # 4. Pack with repak as UE4.27 Pak v11 + Zlib
    cfg.dist_dir.mkdir(parents=True, exist_ok=True)
    out_pak = cfg.dist_dir / cfg.mod.pak_filename
    if out_pak.exists():
        out_pak.unlink()

    cmd = [
        str(cfg.repak_path),
        "pack",
        "--version",
        "V11",
        "--compression",
        "Zlib",
        "--mount-point",
        "../../../",
        str(stage_dir),
        str(out_pak),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise PackagerError(
            f"repak pack failed (exit {res.returncode}): {res.stderr or res.stdout}"
        )
    if not out_pak.exists():
        raise PackagerError(f"Expected output Pak missing: {out_pak}")
    return out_pak
