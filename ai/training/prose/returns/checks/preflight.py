"""Read the original prose in order and verify every link to a previous token."""

from __future__ import annotations

import argparse
import mmap
import sys
from array import array
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from typing import Literal

ROOT = Path("tmp/symbols")
BASES = {
    "pilot": ROOT / "prose" / "pilot",
    "introductions": ROOT / "recurrence" / "single",
    "full": ROOT,
}


def mapped(
    path: Path, code: Literal["I", "Q"] = "I", *, sequential: bool = True
) -> memoryview[int]:
    """Map contiguous unsigned integer records without copying the table."""
    if sys.byteorder != "little" or array("I").itemsize != 4:
        raise RuntimeError("Requires little-endian four-byte unsigned integers")
    with path.open("rb") as stream:
        if path.stat().st_size == 0:
            return memoryview(b"").cast(code)
        buf = mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)
    if hasattr(mmap, "MADV_SEQUENTIAL"):
        buf.madvise(mmap.MADV_SEQUENTIAL if sequential else mmap.MADV_RANDOM)
    return memoryview(buf).cast(code)


def raw(base: Path, split: str) -> Path:
    """Resolve unencoded prose only, without looking up titles or links."""
    folder = ROOT / "encyclopedia" if base == BASES["introductions"] else base / "links"
    return folder / f"{split}.txt"


def classes(first: Sequence[int], alphabet: bytes) -> bytes:
    """Mark distinctive alphabetic spellings, including previously unseen ones."""
    if len(first) < 2 or first[1] or len(alphabet) < len(first) - 1 or alphabet[0]:
        raise ValueError("Unexpected spelling table")
    ceiling = (first[-1] - 1) // 3100
    return bytes(
        int(
            bool(letter) and (w >= len(first) - 1 or first[w + 1] - first[w] <= ceiling)
        )
        for w, letter in enumerate(alphabet)
    )


def check_ranks(
    bits: Sequence[int], offsets: Sequence[int], n: int, links: int
) -> None:
    """Count all set bits independently, including any outside the text."""
    if len(bits) != (n + 63) // 64 or len(offsets) != len(bits) + 1:
        raise ValueError("Wrong number of bit blocks")
    population = 0
    for b, mask in enumerate(bits):
        if offsets[b] != population:
            raise ValueError(("Unexpected start of block", b))
        population += mask.bit_count()
    if offsets[-1] != population or population != links:
        raise ValueError("Wrong number of marked positions")


def source_rows(
    base: Path, split: str, starts: Sequence[int]
) -> Iterator[tuple[int, list[str], memoryview[int]]]:
    """Verify physical row boundaries before yielding the raw and encoded tokens."""
    index = base / "links" / "index" if split == "train" else base / "prose" / split
    n = 0
    with (
        raw(base, split).open(encoding="utf-8") as source,
        (index / "text").open("rb") as coded,
    ):
        if coded.read(8) != bytes(8):
            raise ValueError("Missing initial boundaries")
        for r, line in enumerate(source):
            row = line.casefold().split()
            a = starts[r]
            if not row or starts[r + 1] != a + len(row) + 1:
                raise ValueError(("Length mismatch", r))
            ids = memoryview(coded.read((len(row) + 1) * 4)).cast("I")
            if ids[-1]:
                raise ValueError(("Missing End", r))
            n += 1
            yield a, row, ids[:-1]
        if coded.read(1) or n + 1 != len(starts):
            raise ValueError("Different file lengths")


class Verified(NamedTuple):
    """Complete training counts for the independent pass."""

    paragraphs: int
    spellings: int
    tokens: int
    distinctives: int
    links: int


def train(base: Path, *, progress: bool = False) -> Verified:
    """Decode each token and check its nearest earlier use against the raw row."""
    index = base / "links" / "index"
    work = base / "prose" / "returns"
    with (index / "words").open(encoding="utf-8") as file:
        names = [s.rstrip("\n") for s in file]
    alphabet = bytes(s.isalpha() for s in names)
    if names[0] or (base / "prose" / "train" / "letters").read_bytes() != alphabet:
        raise ValueError("Alphabet mismatch")
    starts = mapped(index / "starts")
    counts = mapped(index / "counts")
    if len(counts) != len(names) + 1 or starts[0] != 2:
        raise ValueError("Inconsistent spellings or row starts")
    observed = array("I", [0]) * len(names)
    special = classes(counts, alphabet)
    previous = mapped(work / "earlier")
    bits = mapped(work / "bits", "Q")
    check_ranks(bits, mapped(work / "offset"), starts[-1], len(previous))
    marked = linked = rows = 0
    for a, row, ids in source_rows(base, "train", starts):
        prior: dict[int, int] = {}
        for p, (word, form) in enumerate(zip(ids, row, strict=True), a):
            if names[word] != form:
                raise ValueError(("Different spelling", rows, p))
            observed[word] += 1
            if special[word]:
                marked += 1
                if word in prior:
                    if (
                        previous[linked] != prior[word]
                        or not (bits[p // 64] >> (p % 64)) & 1
                    ):
                        raise ValueError(("Different earlier occurrence", rows, p))
                    linked += 1
                prior[word] = p
        rows += 1
        if progress and rows % 1_000_000 == 0:
            print(rows, a, linked, file=sys.stderr, flush=True)
    if linked != len(previous):
        raise ValueError("Different number of links")
    for j, freq in enumerate(observed):
        if counts[j + 1] - counts[j] != freq:
            raise ValueError(("Different training frequency", j))
    return Verified(rows, len(names) - 1, counts[-1], marked, linked)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES.keys())
    parser.add_argument("--progress", action="store_true")
    args = parser.parse_args()
    print(args.data, train(BASES[args.data], progress=args.progress))
