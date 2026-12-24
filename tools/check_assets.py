#!/usr/bin/env python3
"""Verifies every file under assets/. PNG: valid structure, size limits, and
no metadata chunks (EXIF, text, timestamps, ICC profiles, thumbnails). Under
tables/ also JSON that parses, and WAV with no metadata chunks.

Usage: check_assets.py <assets-dir>
"""
import json
import struct
import sys
import zlib
from pathlib import Path

SIGNATURE = b"\x89PNG\r\n\x1a\n"
# Pixel data and the chunks needed to interpret it. Everything else is refused.
ALLOWED = {b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND", b"sRGB", b"gAMA", b"cHRM", b"sBIT"}
MAX_EDGE = 4096
MAX_BYTES = 16 * 1024 * 1024
# A table's files may be larger: its music.
MAX_TABLE_BYTES = 32 * 1024 * 1024
WAV_CHUNKS = {b"fmt ", b"fact", b"data"}


def check_json(path: Path) -> list:
    if path.stat().st_size > MAX_TABLE_BYTES:
        return ["file larger than %d bytes" % MAX_TABLE_BYTES]
    try:
        json.loads(path.read_bytes().decode("utf-8"))
    except ValueError as e:
        return ["not JSON: %s" % e]
    return []


def check_wav(path: Path) -> list:
    data = path.read_bytes()
    if len(data) > MAX_TABLE_BYTES:
        return ["file larger than %d bytes" % MAX_TABLE_BYTES]
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return ["not a WAV"]
    errors = []
    kinds = []
    pos = 12
    while pos + 8 <= len(data):
        kind, length = struct.unpack("<4sI", data[pos:pos + 8])
        if pos + 8 + length > len(data):
            errors.append("truncated chunk %r" % kind)
            break
        if kind not in WAV_CHUNKS:
            errors.append("metadata chunk %s is not allowed" % kind.decode("latin-1"))
        kinds.append(kind)
        pos += 8 + length + (length & 1)
    if b"fmt " not in kinds or b"data" not in kinds:
        errors.append("no fmt or data chunk")
    return errors


def check(path: Path, max_bytes: int = MAX_BYTES) -> list:
    errors = []
    data = path.read_bytes()
    if len(data) > max_bytes:
        errors.append("file larger than %d bytes" % max_bytes)
    if not data.startswith(SIGNATURE):
        return errors + ["not a PNG"]
    pos = len(SIGNATURE)
    seen_end = False
    first = True
    pixel_data = b""
    while pos + 12 <= len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        crc_bytes = data[pos + 8 + length:pos + 12 + length]
        if len(body) != length or len(crc_bytes) != 4:
            errors.append("truncated chunk %r" % kind)
            break
        if zlib.crc32(kind + body) & 0xFFFFFFFF != struct.unpack(">I", crc_bytes)[0]:
            errors.append("bad CRC in chunk %r" % kind)
        if first:
            if kind != b"IHDR" or length != 13:
                errors.append("first chunk is not a 13-byte IHDR")
            else:
                width, height = struct.unpack(">II", body[:8])
                if not (0 < width <= MAX_EDGE and 0 < height <= MAX_EDGE):
                    errors.append("size %dx%d outside 1..%d" % (width, height, MAX_EDGE))
            first = False
        if kind not in ALLOWED:
            errors.append("metadata chunk %s is not allowed" % kind.decode("latin-1"))
        if kind == b"IDAT":
            pixel_data += body
        pos += 12 + length
        if kind == b"IEND":
            seen_end = True
            break
    if not pixel_data:
        errors.append("no IDAT pixel data")
    else:
        try:
            zlib.decompress(pixel_data)
        except zlib.error as e:
            errors.append("pixel data does not decompress: %s" % e)
    if not seen_end:
        errors.append("missing IEND")
    elif pos != len(data):
        errors.append("%d bytes of trailing data after IEND" % (len(data) - pos))
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(sys.argv[1])
    if not root.is_dir():
        print("FAIL: %s is not a directory" % root)
        return 1
    # Hidden files (such as .DS_Store) are not tracked and cannot be loaded:
    # the game rejects any name component starting with a dot.
    files = sorted(f for f in root.rglob("*") if not f.name.startswith("."))
    files = [f for f in files if f.is_file() or f.is_symlink()]
    failed = False
    # The game refuses links, so one here would pass this check and then
    # stop the game at startup.
    for f in files:
        if f.is_symlink():
            print("FAIL %s: is a symbolic link" % f.relative_to(root))
            failed = True
    pngs = 0
    for f in files:
        if not f.is_file():
            continue
        table = f.relative_to(root).parts[0] == "tables"
        if f.suffix == ".png":
            pngs += 1
            errors = check(f, MAX_TABLE_BYTES if table else MAX_BYTES)
        elif table and f.suffix == ".json":
            errors = check_json(f)
        elif table and f.suffix == ".wav":
            errors = check_wav(f)
        else:
            errors = ["not a kind of file that belongs here"]
        for e in errors:
            print("FAIL %s: %s" % (f.relative_to(root), e))
            failed = True
    if not pngs:
        print("FAIL: no assets found")
        failed = True
    if not failed:
        print("check_assets: %d file(s) ok" % len(files))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
