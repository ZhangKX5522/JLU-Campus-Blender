"""Shared 16-bit RGB PNG checks. Requires only the Python standard library."""

import json
import os
from pathlib import Path
import struct
import hashlib
import zlib
from uuid import uuid4

ROOT = Path(__file__).resolve().parent.parent
BLEND = ROOT / "JLU.blend"
WIDTH, HEIGHT, FPS, SAMPLES, THRESHOLD = 3840, 1744, 24, 144, 0.015
OUTPUT = (ROOT / os.environ.get("JLU_OUTPUT", "").strip('"')).resolve()
FRAMES = OUTPUT / "frames"
TESTS = OUTPUT / "tests"
PATTERN = "JLU_%06d.png"


def log(*args):
    print("[JLU]", *args, flush=True)


def partial_path(path):
    # A complete output only becomes visible under its final name after validation.
    return path.with_name("." + path.stem + "." + uuid4().hex + ".part" + path.suffix)


def revision(end, record=False):
    """Keep separate scene revisions from silently sharing one frame sequence."""
    file = FRAMES / "JLU_settings.json"
    if not file.exists() and not record:
        return
    digest = hashlib.sha256()
    with BLEND.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    # The same .blend can now render differently if a linked image changes.
    images = {}
    for image in sorted((ROOT / "assets").iterdir()):
        if image.suffix.lower() in (".jpg", ".hdr"):
            with image.open("rb") as stream:
                images[image.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    version = dict(blend_sha256=digest.hexdigest(), images=images, resolution=[WIDTH, HEIGHT],
                   rgb_depth=16, fps=FPS, last=end, samples=SAMPLES,
                   threshold=THRESHOLD, denoiser="OPENIMAGEDENOISE")
    if file.exists():
        if json.loads(file.read_text(encoding="utf8")) != version:
            raise RuntimeError("Existing frames use another JLU.blend or configuration. "
                               "Set JLU_OUTPUT to a new directory or restore the original project.")
    elif record:
        tmp = partial_path(file)
        tmp.write_text(json.dumps(version, indent=2), encoding="utf8")
        os.replace(tmp, file)


def valid_png(path, width=WIDTH, height=HEIGHT):
    """Read every chunk, verify CRCs and the compressed stream, and reject short frames."""
    row = 1 + 6 * width
    expected = row * height
    try:
        with path.open("rb") as f:
            if f.read(8) != b"\x89PNG\r\n\x1a\n":
                return False
            z = zlib.decompressobj()
            total, first, has_pixels = 0, True, False
            while True:
                head = f.read(8)
                if len(head) != 8:
                    return False
                length, kind = struct.unpack(">I4s", head)
                if length > 128 * 1024 * 1024:
                    return False
                if first != (kind == b"IHDR") or (first and length != 13):
                    return False
                first = False
                crc = zlib.crc32(kind)
                left = length
                while left:
                    data = f.read(min(left, 256 * 1024))
                    if not data:
                        return False
                    crc = zlib.crc32(data, crc)
                    left -= len(data)
                    if kind == b"IHDR":
                        if data != struct.pack(">IIBBBBB", width, height, 16, 2, 0, 0, 0):
                            return False
                    elif kind == b"IDAT":
                        has_pixels = True
                        decoded = z.decompress(data, expected + 1 - total)
                        if z.unused_data or z.unconsumed_tail or total + len(decoded) > expected:
                            return False
                        if any(n > 4 for n in decoded[(-total) % row::row]):
                            return False
                        total += len(decoded)
                if f.read(4) != struct.pack(">I", crc):
                    return False
                if kind == b"IEND":
                    return (not length and has_pixels and z.eof and total == expected
                            and not f.read(1))
    except (OSError, ValueError, struct.error, zlib.error):
        return False
