"""Read-only UE4 Pak v11 archive reader for extracting game localization and assets."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import struct
from typing import BinaryIO
import zlib


from astroneer_thai.binary import read_fstring


PAK_MAGIC = 0x5A6F12E1
SUPPORTED_PAK_VERSION = 11


class PakError(RuntimeError):
    """Raised when a Pak archive is malformed or unsupported."""


@dataclass(frozen=True)
class PakEntryInfo:
    """Decoded metadata for a single file entry inside a Pak v11 archive."""

    path: str
    offset: int
    compressed_size: int
    uncompressed_size: int
    compression_method: int
    is_encrypted: bool
    compression_block_size: int


def _decode_encoded_entry(enc: bytes, eo: int, path: str) -> PakEntryInfo:
    flags, = struct.unpack_from("<I", enc, eo)
    eo += 4

    is_off32 = bool((flags >> 31) & 1)
    is_unc32 = bool((flags >> 30) & 1)
    is_sz32 = bool((flags >> 29) & 1)
    comp_method = (flags >> 23) & 0x3F
    is_encrypted = bool((flags >> 22) & 1)
    comp_block_size = (flags & 0x3F) << 11

    if is_off32:
        data_offset, = struct.unpack_from("<I", enc, eo)
        eo += 4
    else:
        data_offset, = struct.unpack_from("<Q", enc, eo)
        eo += 8

    if is_unc32:
        unc_size, = struct.unpack_from("<I", enc, eo)
        eo += 4
    else:
        unc_size, = struct.unpack_from("<Q", enc, eo)
        eo += 8

    if comp_method != 0:
        if is_sz32:
            comp_size, = struct.unpack_from("<I", enc, eo)
        else:
            comp_size, = struct.unpack_from("<Q", enc, eo)
    else:
        comp_size = unc_size

    return PakEntryInfo(
        path=path,
        offset=data_offset,
        compressed_size=comp_size,
        uncompressed_size=unc_size,
        compression_method=comp_method,
        is_encrypted=is_encrypted,
        compression_block_size=comp_block_size,
    )


class PakReader:
    """Read-only UE4 Pak v11 archive reader supporting unencrypted Zlib/raw entries."""

    def __init__(self, pak_path: Path | str) -> None:
        self.pak_path = Path(pak_path)
        self._fp: BinaryIO | None = None
        self.version: int = 0
        self.mount_point: str = ""
        self.entries: dict[str, PakEntryInfo] = {}

    def __enter__(self) -> PakReader:
        self._fp = self.pak_path.open("rb")
        self._parse_index()
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        if self._fp is not None:
            self._fp.close()
            self._fp = None

    def _require_fp(self) -> BinaryIO:
        if self._fp is None:
            raise PakError("PakReader must be used as a context manager")
        return self._fp

    def _parse_index(self) -> None:
        fp = self._require_fp()
        file_size = self.pak_path.stat().st_size
        tail_len = min(512, file_size)
        fp.seek(file_size - tail_len)
        tail = fp.read(tail_len)

        magic_bytes = struct.pack("<I", PAK_MAGIC)
        magic_idx = tail.rfind(magic_bytes)
        if magic_idx < 1:
            raise PakError(f"UE4 Pak magic not found in {self.pak_path}")

        b_encrypted_index = tail[magic_idx - 1]
        if b_encrypted_index != 0:
            raise PakError("Encrypted Pak index is not supported")

        magic, version, index_offset, index_size = struct.unpack_from("<IIQQ", tail, magic_idx)
        if magic != PAK_MAGIC or version != SUPPORTED_PAK_VERSION:
            raise PakError(f"Unsupported Pak version {version} (expected {SUPPORTED_PAK_VERSION})")
        self.version = version

        fp.seek(index_offset)
        idx = fp.read(index_size)
        off = 0
        self.mount_point, off, _ = read_fstring(idx, off)
        _num_entries, _seed = struct.unpack_from("<IQ", idx, off)
        off += 12

        has_path_hash, = struct.unpack_from("<i", idx, off)
        off += 4 + (36 if has_path_hash else 0)

        has_full_dir, = struct.unpack_from("<i", idx, off)
        if not has_full_dir:
            raise PakError("Pak archive lacks FullDirectoryIndex")
        fd_offset, fd_size = struct.unpack_from("<QQ", idx, off + 4)
        off += 4 + 36

        enc_size, = struct.unpack_from("<I", idx, off)
        off += 4
        enc_buf = idx[off : off + enc_size]

        fp.seek(fd_offset)
        fd_buf = fp.read(fd_size)
        self._parse_full_directory_index(fd_buf, enc_buf)

    def _parse_full_directory_index(self, fd_buf: bytes, enc_buf: bytes) -> None:
        off = 0
        dir_count, = struct.unpack_from("<I", fd_buf, off)
        off += 4
        for _ in range(dir_count):
            dir_name, off, _ = read_fstring(fd_buf, off)
            file_count, = struct.unpack_from("<I", fd_buf, off)
            off += 4
            for _ in range(file_count):
                file_name, off, _ = read_fstring(fd_buf, off)
                enc_offset, = struct.unpack_from("<i", fd_buf, off)
                off += 4
                if enc_offset < 0:
                    continue
                full_path = f"{dir_name}{file_name}".lstrip("/")
                self.entries[full_path] = _decode_encoded_entry(enc_buf, enc_offset, full_path)

    def list_files(self) -> list[str]:
        """Return sorted list of all file paths in the Pak archive."""
        return sorted(self.entries.keys())

    def has_file(self, pak_path: str) -> bool:
        """Check whether a normalized path exists in the Pak archive."""
        return pak_path.lstrip("/") in self.entries

    def read_file(self, pak_path: str) -> bytes:
        """Read, decompress, and SHA-1 verify an entry's payload bytes."""
        key = pak_path.lstrip("/")
        if key not in self.entries:
            raise KeyError(f"Path not found in Pak: {pak_path}")
        entry = self.entries[key]
        if entry.is_encrypted:
            raise PakError(f"Encrypted entry is not supported: {pak_path}")

        fp = self._require_fp()
        fp.seek(entry.offset)
        hdr = fp.read(48)
        _offset, _comp_sz, unc_sz, comp_method = struct.unpack("<QQQI", hdr[:28])
        expected_sha1 = hdr[28:48]

        if comp_method == 0:
            fp.read(5)  # flags (1) + compression block size (4)
            payload = fp.read(unc_sz)
            if hashlib.sha1(payload).digest() != expected_sha1:
                raise PakError(f"SHA-1 mismatch reading uncompressed entry: {pak_path}")
            return payload

        if comp_method != 1:
            raise PakError(f"Unsupported compression method {comp_method} for {pak_path}")

        block_count, = struct.unpack("<I", fp.read(4))
        block_ranges = [struct.unpack("<QQ", fp.read(16)) for _ in range(block_count)]
        fp.read(5)  # flags (1) + compression block size (4)

        compressed_all = bytearray()
        uncompressed = bytearray()
        for start, end in block_ranges:
            fp.seek(entry.offset + start)
            chunk = fp.read(end - start)
            compressed_all.extend(chunk)
            uncompressed.extend(zlib.decompress(chunk))

        if hashlib.sha1(compressed_all).digest() != expected_sha1:
            raise PakError(f"SHA-1 mismatch reading compressed entry: {pak_path}")
        if len(uncompressed) != unc_sz:
            raise PakError(
                f"Decompressed size mismatch for {pak_path}: {len(uncompressed)} != {unc_sz}"
            )
        return bytes(uncompressed)

    def extract_file(self, pak_path: str, dest_path: Path) -> Path:
        """Extract a single entry to dest_path without altering the source Pak."""
        data = self.read_file(pak_path)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_bytes(data)
        return dest_path
