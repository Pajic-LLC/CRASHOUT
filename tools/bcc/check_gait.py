"""Fail before cooking an older Tyler animation bank under the correct skeleton id."""

from pathlib import Path
from math import isclose, isfinite
import sys

DURATIONS = [
    ("idle", 2.5),
    ("walk", 0.94),
    ("ride", 2.5),
    ("jog", 0.70),
    ("sprint", 0.60),
]


def verify(path):
    blocks = Path(path).read_text().split("\nclip ")
    if len(blocks) != len(DURATIONS) + 1 or not blocks[0].startswith(
        "vice-rig 2\nid c9000000-0000-4000-8000-000000002198\n"
    ):
        raise ValueError("Unexpected Tyler rig or clip bank")
    for (name, duration), block in zip(DURATIONS, blocks[1:]):
        header, *rows = block.splitlines()
        label, length = header.split()
        if label != f'"{name}"' or not isclose(float(length), duration, abs_tol=1e-6):
            raise ValueError(
                f"Stale or misordered clip {header}. Rebuild the fitted actor."
            )
        required = {(i, j) for i in range(21) for j in range(2)}
        for row in rows:
            tag, node, channel, mode, count, *raw = row.split()
            required.remove((int(node), int(channel)))
            a = list(map(float, raw))
            if (
                tag != "track"
                or mode != "1"
                or len(a) != 5 * int(count)
                or len(a) < 10
                or not all(map(isfinite, a))
            ):
                raise ValueError(f"Malformed {name} track")
            if (
                a[0] != 0
                or abs(a[-5] - duration) > 1e-6
                or any(b <= v for v, b in zip(a[::5], a[5::5]))
            ):
                raise ValueError(f"Invalid time range in {name}")
            start, end = a[1:5], a[-4:]
            signs = [-1, 1] if channel == "1" else [1]
            if (
                min(max(abs(x - s * y) for x, y in zip(start, end)) for s in signs)
                > 1e-5
            ):
                raise ValueError(f"Open loop in {name} node {node}")
        if required:
            raise ValueError(f"Missing {name} tracks {required}")


if __name__ == "__main__":
    verify(sys.argv[1])
    print("Verified Tyler clip order, durations and 210 loop boundaries")
