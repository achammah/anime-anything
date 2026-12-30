#!/usr/bin/env python3
"""Draw twelve 1600 × 900 staging diagrams for assets/signal.json.

Run python3 scripts/signal_study.py --out PATH. Requires NumPy.
Each plate freezes one phase of the continuous shot. All coordinates
are in the locked camera's pixel space, with the origin at top left.
"""

import argparse
import json
from pathlib import Path
import struct
import zlib

try:
    import numpy as np
except ImportError:
    raise SystemExit("Install NumPy to render the optional Signal diagrams.") from None


WIDTH, HEIGHT = 1600, 900
UPPER, LOWER = 270, 630
INK = (7, 31, 52)
GOLD = (255, 193, 85)
SEAFOAM = (103, 217, 187)
IVORY = (255, 239, 201)

# Gold x, seafoam x, gold radius, seafoam radius, horizontal velocities (sign only).
def load_poses():
    data = json.loads((Path(__file__).resolve().parents[1] / 'assets' / 'signal.json').read_text(encoding='utf8'))
    return [s['diagram_pose'] for scene in data['scenes'] for s in scene['shots']]


X = np.arange(WIDTH, dtype=np.float32)[None, :] + 0.5
Y = np.arange(HEIGHT, dtype=np.float32)[:, None] + 0.5


def paint(field, color, alpha):
    """Composite a mathematically defined coverage field over the ink."""
    for channel, intensity in zip(field, color):
        channel += alpha * (intensity - channel)


def edge(distance):
    """One pixel of antialiasing along a signed contour."""
    return np.clip(0.5 - distance, 0, 1)


def halo(distance, scale):
    return np.exp(-np.square(distance / scale))


def pulse(field, color, cx, cy, radius, velocity):
    dx, dy = X - cx, Y - cy
    distance = np.hypot(dx, dy)
    # Inset the seven-pixel stroke so the outer edge lands on its exact radius.
    ring = abs(distance - (radius - 3.5))
    paint(field, color, 0.09 * halo(distance, 172) + 0.07 * halo(ring, 31))

    if velocity:
        # Keep the wake on the old side of the moving centre, including on return.
        strength = np.clip(1 + velocity * dx / (50 if velocity == -1 and cx == 1410 else 260), 0, 1) * (velocity * dx < 0)
        paint(field, color, 0.21 * strength * halo(dy, 17))
        paint(field, color, strength * edge(abs(dy) - 6 * strength))

    paint(field, color, 0.21 * halo(ring, 7))
    paint(field, color, edge(ring - 3.5))
    paint(field, color, 0.34 * halo(distance, 54))
    paint(field, color, edge(distance - 29))


def render(number, pose):
    gx, sx, gr, sr, gv, sv = pose
    mid = (UPPER + LOWER) / 2
    field = np.empty((3, HEIGHT, WIDTH), dtype=np.float32)
    field[:] = np.array(INK)[:, None, None]
    for rail in (UPPER, LOWER):
        paint(field, IVORY, 0.35 * edge(abs(Y - rail) - 2))

    pulse(field, GOLD, gx, UPPER, gr, gv)
    pulse(field, SEAFOAM, sx, LOWER, sr, sv)

    # The first alignment lacks amplitude. Equal amplitude alone also fails.
    # A third light can exist only on simultaneous tangency of both contours.
    if gx == sx and gr + sr == LOWER - UPPER:
        distance = np.hypot(X - gx, Y - mid)
        if number == 11:
            ripple = abs(distance - (360 - 1.75))
            paint(field, IVORY, 0.09 * halo(ripple, 12))
            paint(field, IVORY, 0.82 * edge(ripple - 1.75))
        paint(field, IVORY, 0.22 * halo(distance, 73) + 0.46 * halo(distance, 28))
        paint(field, IVORY, edge(distance - 16))

    # A fixed halftone softens quantization in the low-light gradients.
    tile = np.array([[0, 8, 2, 10], [12, 4, 14, 6],
                     [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32)
    field += np.tile((tile + 0.5) / 16, (HEIGHT // 4, WIDTH // 4))
    return field.transpose(1, 2, 0).astype(np.uint8)


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))


def png(rgb):
    # Standard PNG RGB8, Sub filter. No image library or external files needed.
    header = struct.pack(">2I5B", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    rows = np.empty((HEIGHT, 1 + 3 * WIDTH), dtype=np.uint8)
    rows[:, 0] = 1
    rows[:, 1:4] = rgb[:, 0]
    rows[:, 4:] = (rgb[:, 1:] - rgb[:, :-1]).reshape(HEIGHT, -1)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(rows.tobytes())) + chunk(b"IEND", b""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="directory for 01.png through 12.png")
    out = parser.parse_args().out
    poses = load_poses()
    paths = [out / f"{n:02d}.png" for n in range(1, len(poses) + 1)]
    try:
        out.mkdir(parents=True, exist_ok=True)
        for path in paths:
            if path.exists() or path.is_symlink():
                parser.error(f"Refusing to overwrite {path}")
        for number, (path, pose) in enumerate(zip(paths, poses), 1):
            data = png(render(number, pose))
            with path.open("xb") as target:
                target.write(data)
    except OSError as error:
        parser.error(str(error))
    print(f"Wrote {len(paths)} staging diagrams to {out}")


if __name__ == "__main__":
    main()
