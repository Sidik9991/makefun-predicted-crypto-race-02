"""Custom avatar for the Gecko Gamma Desk agent — pure stdlib PNG.

Dark desk-green field, a ring of candlesticks, and a gecko-eye motif
(two amber discs with vertical pupils) so the profile reads at 64px.
Deterministic: same bytes every run.
"""
from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

S = 512
BG = (10, 26, 22)
GRID = (18, 44, 38)
UP = (46, 204, 143)
DOWN = (235, 87, 87)
AMBER = (245, 176, 65)
INK = (8, 18, 15)
CREAM = (240, 234, 214)


def pixel(x: int, y: int) -> tuple[int, int, int]:
    # faint grid
    if x % 64 == 0 or y % 64 == 0:
        base = GRID
    else:
        base = BG
    cx, cy = S / 2, S / 2
    # candlestick ring
    for i in range(12):
        ang = i * math.tau / 12
        bx = cx + 196 * math.cos(ang)
        by = cy + 196 * math.sin(ang)
        h = 34 + 26 * math.sin(i * 2.3)
        if abs(x - bx) < 13 and abs(y - by) < h:
            return UP if i % 3 else DOWN
        if abs(x - bx) < 3 and abs(y - by) < h + 18:
            return UP if i % 3 else DOWN
    # gecko eyes
    for ex in (cx - 82, cx + 82):
        d = math.hypot(x - ex, y - cy + 10)
        if d < 62:
            if abs(x - ex) < 10 and abs(y - cy + 10) < 46:
                return INK
            return AMBER
        if d < 70:
            return CREAM
    # smile arc
    d = math.hypot(x - cx, y - (cy + 26))
    if 92 < d < 104 and y > cy + 60:
        return CREAM
    return base


def write_png(path: Path) -> None:
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        for x in range(S):
            raw.extend(pixel(x, y))
    def chunk(kind: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)
    print(f"avatar.png {len(png)} bytes")


if __name__ == "__main__":
    write_png(Path(__file__).resolve().parent / "avatar.png")
