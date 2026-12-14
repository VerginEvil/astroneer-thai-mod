"""Shared UE4 binary FString helpers."""

from __future__ import annotations

import struct


def read_fstring(
    buf: bytes,
    offset: int,
    *,
    narrow_encoding: str = "utf-8",
) -> tuple[str, int, bool]:
    """Read a UE4 length-prefixed FString, returning (text, next_offset, is_utf16)."""
    length, = struct.unpack_from("<i", buf, offset)
    offset += 4
    if length == 0:
        return "", offset, False
    if length > 0:
        raw = buf[offset : offset + length - 1]
        return raw.decode(narrow_encoding, errors="replace"), offset + length, False
    unit_count = -length
    raw = buf[offset : offset + unit_count * 2 - 2]
    return raw.decode("utf-16-le", errors="replace"), offset + unit_count * 2, True
