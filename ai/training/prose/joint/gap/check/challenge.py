"""Change the unavailable right side and compare every remaining pilot forecast."""

from __future__ import annotations

import subprocess
from array import array
from collections import Counter
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory

from .replay import (
    DECISION,
    GAP,
    HEADER,
    HERE,
    METHODS,
    PILOT,
    SCRATCH,
    Training,
    compile_cpp,
    read,
)

ROW = HEADER.size + DECISION.size * len(METHODS)
ID = Struct("<I")
LITERAL = Struct("<I28x")
STRIDE = 53
UNSEEN = 1_000_000_000


def forecasts(raw: bytes) -> dict[int, bytes]:
    """Keep the lower length and five decision records for each active cut."""
    if len(raw) % ROW:
        raise ValueError("Truncated forecast")
    out = {}
    previous = -1
    for pos in range(0, len(raw), ROW):
        (i,) = ID.unpack_from(raw, pos)
        if i <= previous:
            raise ValueError("Forecast sequence contains duplicates or reversals")
        out[i] = raw[pos + ID.size : pos + ROW]
        previous = i
    return out


def make_input(root: Path, extra: int) -> dict[int, int]:
    """Make new rows of visible prefixes only, padding some with decoys."""
    prompts = root / "prose" / "dev"
    prompts.mkdir(parents=True)
    one = prompts.parent / "literal"
    one.mkdir()
    (root / "links").symlink_to((PILOT / "links").resolve(), target_is_directory=True)
    source = PILOT / "links"
    train = Training(read(source / "train.txt"))
    known = len(train.ids)
    parts = []
    offset = 0
    for row in read(source / "dev.txt"):
        q = train.encode(row)
        for length in range(1, len(row) + 1):
            if not (offset + length - 1) % STRIDE:
                parts.append((offset, q[:length]))
        offset += len(row)
    if len(train.ids) + known >= UNSEEN:
        raise ValueError("Overlapping known and reassigned IDs")
    padding = tuple(j + 1 if j % 2 == 0 else 2 * UNSEEN + j for j in range(extra))
    starts = array("I", [2])
    text = array("I", [0, 0])
    mapping = {}
    with (one / "dev.one").open("wb") as out:
        for offset, prefix in reversed(parts):
            for j, symbol in enumerate(prefix):
                mapping[len(text) - len(starts) - 1] = offset + j
                text.append(symbol if symbol <= known else UNSEEN - symbol)
                out.write(LITERAL.pack(train.width(prefix[: j + 1])))
            for j, symbol in enumerate(padding, 1):
                text.append(symbol)
                out.write(LITERAL.pack(train.width(prefix + padding[:j])))
            text.append(0)
            starts.append(len(text))
    (prompts / "starts").write_bytes(starts.tobytes())
    (prompts / "text").write_bytes(text.tobytes())
    return mapping


def challenge() -> None:
    """Present the same prefixes ending immediately and followed by seven decoys."""
    records = GAP / "pilot"
    widths = (records / "widths").read_bytes()
    original = forecasts((records / "forecasts").read_bytes())
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=SCRATCH) as temp:
        exe = Path(temp) / "write"
        compile_cpp(HERE.parent / "write.cpp", exe)
        for extra, workers in ((0, 1), (7, 2)):
            base = Path(temp) / str(extra)
            mapping = make_input(base, extra)
            subprocess.run([exe, base, "dev", base, str(workers)], check=True)
            parts = [base / str(j) for j in range(workers)]
            actual = forecasts(b"".join((p / "forecasts").read_bytes() for p in parts))
            lower = b"".join((p / "widths").read_bytes() for p in parts)
            tally = Counter()
            for new, old in mapping.items():
                if lower[new] != widths[old] or actual.get(new) != original.get(old):
                    raise ValueError(f"Changed answer at old {old}, new {new}")
                tally["checked"] += 1
                tally["active"] += old in original
            print(
                extra,
                "decoys",
                *sorted(tally.items()),
                "unique",
                len(set(mapping.values())),
            )


if __name__ == "__main__":
    challenge()
