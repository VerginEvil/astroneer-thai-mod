"""Automated pre-build QA Gate validating placeholders, tags, newlines, keys, and UI length."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re
from typing import Mapping

from astroneer_thai.catalog import NamespaceCatalog
from astroneer_thai.config import QAConfig
from astroneer_thai.locres import LocresDocument


_CURLY_PLACEHOLDER_RE = re.compile(r"\{[A-Za-z0-9_]+\}")
_ANGLE_TOKEN_RE = re.compile(
    r"</?(?:exo_request_module|UNSET|end of file|EMAIL@ADDRESS|[A-Za-z][A-Za-z0-9_]*)>"
)
_PROMPT_ANGLE_RE = re.compile(r"^<[^<>]+>$")


@dataclass(frozen=True)
class QAIssue:
    """Single validation error or warning detected by the QA Gate."""

    severity: str  # "error" | "warning"
    code: str
    namespace: str
    key: str
    message: str


@dataclass(frozen=True)
class QAReport:
    """Validation summary produced before compiling Game.locres."""

    errors: list[QAIssue]
    warnings: list[QAIssue]

    @property
    def ok(self) -> bool:
        """Return True when zero blocking errors were found."""
        return len(self.errors) == 0


def validate_catalog(
    catalog: Mapping[str, NamespaceCatalog],
    base_doc: LocresDocument,
    qa_cfg: QAConfig,
) -> QAReport:
    """Validate translation catalog completeness and string safety against base_doc."""
    errors: list[QAIssue] = []
    warnings: list[QAIssue] = []

    expected_by_pair = {(e.namespace, e.key): e.text for e in base_doc.entries}
    actual_by_pair: dict[tuple[str, str], tuple[str, str, str]] = {}

    for ns, ns_cat in catalog.items():
        for entry in ns_cat.entries:
            pair = (ns, entry.key)
            if pair in actual_by_pair:
                errors.append(
                    QAIssue("error", "DUPLICATE_KEY", ns, entry.key, "Duplicate key in catalog")
                )
            actual_by_pair[pair] = (entry.source, entry.target, entry.status)

    for pair, base_source in expected_by_pair.items():
        ns, key = pair
        if pair not in actual_by_pair:
            errors.append(
                QAIssue("error", "MISSING_KEY", ns, key, "Key present in Game.locres is missing from catalog")
            )
            continue

        cat_source, target, _ = actual_by_pair[pair]
        if cat_source != base_source:
            errors.append(
                QAIssue(
                    "error",
                    "SOURCE_MISMATCH",
                    ns,
                    key,
                    "Catalog source differs from base Game.locres (run sync first)",
                )
            )
            continue

        if target == "":
            if not qa_cfg.allow_untranslated_in_build and base_source.strip() != "":
                errors.append(
                    QAIssue("error", "UNTRANSLATED_KEY", ns, key, "Target translation is empty")
                )
            continue

        # 1. Curly placeholders: {0}, {itemName}, etc.
        src_curly = Counter(_CURLY_PLACEHOLDER_RE.findall(base_source))
        tgt_curly = Counter(_CURLY_PLACEHOLDER_RE.findall(target))
        if src_curly != tgt_curly:
            errors.append(
                QAIssue(
                    "error",
                    "PLACEHOLDER_MISMATCH",
                    ns,
                    key,
                    f"Placeholders differ: expected {dict(src_curly)}, got {dict(tgt_curly)}",
                )
            )

        # 2. Angle-bracket engine tokens & UI prompt delimiters
        src_tags = Counter(_ANGLE_TOKEN_RE.findall(base_source))
        tgt_tags = Counter(_ANGLE_TOKEN_RE.findall(target))
        if src_tags != tgt_tags:
            errors.append(
                QAIssue(
                    "error",
                    "TAG_MISMATCH",
                    ns,
                    key,
                    f"Angle tags differ: expected {dict(src_tags)}, got {dict(tgt_tags)}",
                )
            )
        elif _PROMPT_ANGLE_RE.match(base_source) and not _PROMPT_ANGLE_RE.match(target):
            errors.append(
                QAIssue(
                    "error",
                    "TAG_MISMATCH",
                    ns,
                    key,
                    "Prompt text must preserve outer <...> angle delimiters",
                )
            )

        # 3. Newline structure integrity
        src_nl = base_source.count("\n")
        tgt_nl = target.count("\n")
        if src_nl != tgt_nl:
            errors.append(
                QAIssue(
                    "error",
                    "NEWLINE_MISMATCH",
                    ns,
                    key,
                    f"Newline count mismatch: expected {src_nl}, got {tgt_nl}",
                )
            )

        # 4. Short UI label length overflow warning (non-blocking)
        if 0 < len(base_source) <= qa_cfg.short_label_max_source_len:
            ratio = len(target) / len(base_source)
            if ratio > qa_cfg.length_warning_ratio:
                warnings.append(
                    QAIssue(
                        "warning",
                        "LENGTH_OVERFLOW",
                        ns,
                        key,
                        f"Target length {len(target)} is {ratio:.2f}x source ({len(base_source)})",
                    )
                )

    for pair in actual_by_pair:
        if pair not in expected_by_pair:
            ns, key = pair
            errors.append(
                QAIssue("error", "UNEXPECTED_KEY", ns, key, "Key does not exist in base Game.locres")
            )

    return QAReport(errors=errors, warnings=warnings)
