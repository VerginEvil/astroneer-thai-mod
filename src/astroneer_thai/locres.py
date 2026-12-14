"""Bidirectional UE4 Locres v3 parser and hash-preserving compiler."""

from __future__ import annotations

from dataclasses import dataclass
import struct
from typing import Mapping

from astroneer_thai.binary import read_fstring


LOCRES_V3_MAGIC = bytes.fromhex("0e147475674a03fc4a15909dc3377f1b")
SUPPORTED_LOCRES_VERSION = 3


class LocresError(RuntimeError):
    """Raised when a Locres binary is malformed or unsupported."""


@dataclass(frozen=True)
class StringTableEntry:
    """Entry in the Locres v3 deduplicated string array."""

    text: str
    ref_count: int
    is_utf16: bool


@dataclass(frozen=True)
class LocresEntry:
    """Single localization record preserving original UE4 hashes."""

    namespace_hash: int
    namespace: str
    key_hash: int
    key: str
    source_hash: int
    string_index: int
    text: str
    string_index_table_offset: int


@dataclass(frozen=True)
class LocresDocument:
    """Parsed Locres v3 binary document."""

    version: int
    localized_key_count: int
    namespace_count: int
    entries: tuple[LocresEntry, ...]
    strings: tuple[StringTableEntry, ...]
    raw_entry_table: bytes


def _encode_fstring(text: str) -> bytes:
    if text == "":
        return struct.pack("<i", 0)
    if text.isascii():
        raw = text.encode("ascii")
        return struct.pack("<i", len(raw) + 1) + raw + b"\x00"
    raw16 = text.encode("utf-16-le")
    unit_count = len(raw16) // 2 + 1
    return struct.pack("<i", -unit_count) + raw16 + b"\x00\x00"


def parse_locres(data: bytes) -> LocresDocument:
    """Parse a UE4 Locres v3 binary into structured entries and string array."""
    if len(data) < 25:
        raise LocresError("Locres data is shorter than 25-byte header")
    if data[:16] != LOCRES_V3_MAGIC:
        raise LocresError("Invalid Locres magic header")
    version = data[16]
    if version != SUPPORTED_LOCRES_VERSION:
        raise LocresError(f"Unsupported Locres version {version} (expected {SUPPORTED_LOCRES_VERSION})")

    string_array_offset, = struct.unpack_from("<Q", data, 17)
    if string_array_offset > len(data):
        raise LocresError("StringArrayOffset exceeds file length")

    off = string_array_offset
    str_count, = struct.unpack_from("<I", data, off)
    off += 4
    strings: list[StringTableEntry] = []
    for _ in range(str_count):
        text, off, is_utf16 = read_fstring(data, off, narrow_encoding="latin-1")
        ref_count, = struct.unpack_from("<i", data, off)
        off += 4
        strings.append(StringTableEntry(text=text, ref_count=ref_count, is_utf16=is_utf16))
    if off != len(data):
        raise LocresError(f"Trailing bytes after Locres string array: {off} != {len(data)}")

    table_start = 25
    raw_entry_table = data[table_start:string_array_offset]
    off = 0
    localized_key_count, namespace_count = struct.unpack_from("<II", raw_entry_table, off)
    off += 8

    entries: list[LocresEntry] = []
    for _ in range(namespace_count):
        ns_hash, = struct.unpack_from("<I", raw_entry_table, off)
        off += 4
        ns_name, off, _ = read_fstring(raw_entry_table, off, narrow_encoding="latin-1")
        key_count, = struct.unpack_from("<I", raw_entry_table, off)
        off += 4
        for _ in range(key_count):
            key_hash, = struct.unpack_from("<I", raw_entry_table, off)
            off += 4
            key_name, off, _ = read_fstring(raw_entry_table, off, narrow_encoding="latin-1")
            src_hash, = struct.unpack_from("<I", raw_entry_table, off)
            off += 4
            str_idx_offset = off
            str_idx, = struct.unpack_from("<i", raw_entry_table, off)
            off += 4
            if str_idx < 0 or str_idx >= len(strings):
                raise LocresError(f"Invalid string index {str_idx} for ({ns_name!r}, {key_name!r})")
            entries.append(
                LocresEntry(
                    namespace_hash=ns_hash,
                    namespace=ns_name,
                    key_hash=key_hash,
                    key=key_name,
                    source_hash=src_hash,
                    string_index=str_idx,
                    text=strings[str_idx].text,
                    string_index_table_offset=str_idx_offset,
                )
            )

    if off != len(raw_entry_table):
        raise LocresError(f"Locres entry table size mismatch: {off} != {len(raw_entry_table)}")

    return LocresDocument(
        version=version,
        localized_key_count=localized_key_count,
        namespace_count=namespace_count,
        entries=tuple(entries),
        strings=tuple(strings),
        raw_entry_table=raw_entry_table,
    )


def compile_locres(
    doc: LocresDocument,
    translations: Mapping[tuple[str, str], str] | None = None,
) -> bytes:
    """Recompile a Locres v3 binary preserving every Namespace/Key/Source hash byte-for-byte."""
    overrides = translations or {}
    patched_table = bytearray(doc.raw_entry_table)

    string_to_idx: dict[str, int] = {}
    ordered_strings: list[str] = []
    ref_counts: list[int] = []

    for entry in doc.entries:
        resolved_text = overrides.get((entry.namespace, entry.key), entry.text)
        idx = string_to_idx.get(resolved_text)
        if idx is None:
            idx = len(ordered_strings)
            string_to_idx[resolved_text] = idx
            ordered_strings.append(resolved_text)
            ref_counts.append(1)
        else:
            ref_counts[idx] += 1
        struct.pack_into("<i", patched_table, entry.string_index_table_offset, idx)

    string_array = bytearray(struct.pack("<I", len(ordered_strings)))
    for text, count in zip(ordered_strings, ref_counts, strict=True):
        string_array.extend(_encode_fstring(text))
        string_array.extend(struct.pack("<i", count))

    string_array_offset = 25 + len(patched_table)
    header = LOCRES_V3_MAGIC + struct.pack("<BQ", doc.version, string_array_offset)
    return header + bytes(patched_table) + bytes(string_array)
