"""Command-line interface for the ASTRONEER Thai localization build pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

from astroneer_thai.catalog import (
    catalog_to_translation_map,
    compute_catalog_stats,
    load_catalog,
    sync_catalog,
)
from astroneer_thai.config import ProjectConfig, load_config
from astroneer_thai.csv_bridge import export_csv, import_csv
from astroneer_thai.deploy import clean_paks, deploy_pak
from astroneer_thai.fonts import audit_font_file
from astroneer_thai.locres import LocresDocument, parse_locres
from astroneer_thai.packager import build_patch_pak
from astroneer_thai.pak import PakReader
from astroneer_thai.qa import validate_catalog


def _read_base_locres(cfg: ProjectConfig) -> LocresDocument:
    with PakReader(cfg.base_pak_path) as pak:
        return parse_locres(pak.read_file(cfg.source_locres_pak_path))


def _cmd_extract(cfg: ProjectConfig) -> int:
    doc = _read_base_locres(cfg)
    report = sync_catalog(doc, cfg.translations_dir)
    print(
        f"Synced {report.total_keys} keys across {report.namespace_count} namespaces: "
        f"added={report.added}, preserved={report.preserved}, "
        f"source_changed={report.source_changed}, removed={report.removed}"
    )
    return 0


def _cmd_validate(cfg: ProjectConfig, strict: bool, show_warnings: bool = True) -> int:
    doc = _read_base_locres(cfg)
    catalog = load_catalog(cfg.translations_dir)
    qa_cfg = cfg.qa
    if strict and qa_cfg.allow_untranslated_in_build:
        from dataclasses import replace

        qa_cfg = replace(qa_cfg, allow_untranslated_in_build=False)
    report = validate_catalog(catalog, doc, qa_cfg)
    for err in report.errors:
        print(f"[ERROR] {err.code} [{err.namespace}] {err.key}: {err.message}")
    if show_warnings:
        for warn in report.warnings[:25]:
            print(f"[WARN] {warn.code} [{warn.namespace}] {warn.key}: {warn.message}")
        if len(report.warnings) > 25:
            print(f"... and {len(report.warnings) - 25} more warning(s)")
    print(
        f"QA Gate: {len(report.errors)} error(s), {len(report.warnings)} warning(s)"
    )
    return 0 if report.ok else 1


def _cmd_build(cfg: ProjectConfig) -> int:
    doc = _read_base_locres(cfg)
    catalog = load_catalog(cfg.translations_dir)
    report = validate_catalog(catalog, doc, cfg.qa)
    if not report.ok:
        for err in report.errors[:20]:
            print(f"[ERROR] {err.code} [{err.namespace}] {err.key}: {err.message}")
        print(f"Build blocked by QA Gate ({len(report.errors)} errors)")
        return 1
    if report.warnings:
        print(f"QA Gate: 0 error(s), {len(report.warnings)} length warning(s)")
    translations = catalog_to_translation_map(catalog)
    out_pak = build_patch_pak(cfg, doc, translations)
    print(f"Built Patch Pak: {out_pak} ({out_pak.stat().st_size} bytes)")
    return 0


def _cmd_deploy(cfg: ProjectConfig) -> int:
    dst = deploy_pak(cfg)
    print(f"Deployed to: {dst}")
    return 0


def _cmd_clean(cfg: ProjectConfig) -> int:
    removed = clean_paks(cfg)
    if not removed:
        print("No managed Thai Patch Paks found in game Paks directory.")
    for path in removed:
        print(f"Removed: {path}")
    return 0


def _cmd_stats(cfg: ProjectConfig) -> int:
    catalog = load_catalog(cfg.translations_dir)
    st = compute_catalog_stats(catalog)
    pct = (st.translated / st.total * 100.0) if st.total else 0.0
    print(
        f"Catalog: {st.total} keys across {len(catalog)} namespaces | "
        f"translated={st.translated} ({pct:.1f}%) | "
        f"reviewed={st.reviewed}, draft={st.draft}, todo={st.todo}, needs_review={st.needs_review}"
    )
    return 0


def _cmd_audit_fonts(cfg: ProjectConfig) -> int:
    ver = subprocess.run([str(cfg.repak_path), "--version"], capture_output=True, text=True)
    print(f"repak: {ver.stdout.strip() or ver.stderr.strip()}")
    ok = True
    for name, spec in cfg.font_families.items():
        marker = "*" if name == cfg.active_font_family else " "
        print(f"{marker} Font family '{name}' (license={spec.license_path.exists()}):")
        for label, path in spec.role_paths().items():
            rep = audit_font_file(path)
            if rep.missing_thai_codepoints or not (rep.has_gpos and rep.has_gsub):
                ok = False
            print(
                f"    {label:8s}: {path.name} missing_thai={len(rep.missing_thai_codepoints)} "
                f"GPOS={rep.has_gpos} GSUB={rep.has_gsub} "
                f"hhea={rep.hhea_ascent}/{rep.hhea_descent}"
            )
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(prog="astroneer-thai")
    parser.add_argument("--config", default="config.toml", help="Path to config.toml")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("extract", help="Extract/diff-sync Game.locres into namespace JSONs")
    sub.add_parser("sync", help="Alias for non-destructive Patch Diff Sync")

    p_val = sub.add_parser("validate", help="Run pre-build QA Gate checks")
    p_val.add_argument("--strict", action="store_true", help="Fail on untranslated keys")

    sub.add_parser("build", help="Validate and pack Patch Pak (_P.pak)")

    sub.add_parser("deploy", help="Copy built _P.pak to game Paks directory")
    sub.add_parser("clean", help="Remove managed _P.pak from game Paks directory")
    sub.add_parser("stats", help="Show translation completion summary")
    sub.add_parser("audit-fonts", help="Verify repak and Thai OFL font payloads")

    p_exp = sub.add_parser("export-csv", help="Export catalog entries to UTF-8 BOM CSV")
    p_exp.add_argument("output", type=Path)
    p_exp.add_argument("--namespace", action="append", dest="namespaces")
    p_exp.add_argument("--status", action="append", dest="statuses")

    p_imp = sub.add_parser("import-csv", help="Import reviewed CSV edits back into catalog")
    p_imp.add_argument("input", type=Path)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the astroneer-thai CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config(args.config)

    if args.command in ("extract", "sync"):
        return _cmd_extract(cfg)
    if args.command == "validate":
        return _cmd_validate(cfg, strict=args.strict)
    if args.command == "build":
        return _cmd_build(cfg)
    if args.command == "deploy":
        return _cmd_deploy(cfg)
    if args.command == "clean":
        return _cmd_clean(cfg)
    if args.command == "stats":
        return _cmd_stats(cfg)
    if args.command == "audit-fonts":
        return _cmd_audit_fonts(cfg)
    if args.command == "export-csv":
        n = export_csv(cfg.translations_dir, args.output, args.namespaces, args.statuses)
        print(f"Exported {n} row(s) to {args.output}")
        return 0
    if args.command == "import-csv":
        n = import_csv(cfg.translations_dir, args.input)
        print(f"Updated {n} catalog entry(ies) from {args.input}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
