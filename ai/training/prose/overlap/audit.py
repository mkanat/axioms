"""Check all witness locations and test every verdict against other observations."""

from __future__ import annotations

import argparse
from array import array
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.corpus.links.lookup import Paragraphs

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

UNAVAILABLE = 2**32 - 1
STEP = 8 * 1024 * 1024
STRIDE = 4093


def numbers(path: Path) -> memoryview[int]:
    """Read one table of unsigned indices."""
    return memoryview(path.read_bytes()).cast("I")


class Check(NamedTuple):
    """A positive match and its exact starting positions in both texts."""

    training: int
    local: int
    length: int


class Records:
    """Check one report without opening the editorial references."""

    def __init__(self, root: Path, split: str) -> None:
        """Load only the scoring split and its reported witness locations."""
        self.root, self.split = root, split
        base = root / "prose"
        data = base / split
        out = base / "overlap"
        self.starts = numbers(data / "starts")
        self.text = numbers(data / "text")
        self.rows = numbers(out / (split + ".rows"))
        self.runs = numbers(out / (split + ".starts"))
        self.six = numbers(out / (split + ".six"))
        self.count = len(self.starts) - 1
        if (
            self.starts[0] != 2
            or self.starts[-1] != len(self.text)
            or len(self.six) != len(self.text) - 2 - self.count
            or len(self.rows) != 2 * self.count
            or len(self.runs) != self.count
        ):
            raise ValueError("Inconsistent table lengths")
        self.train = root / "links" / "index"

    def row(self, r: int) -> tuple[int, int, int]:
        """Give paragraph beginning and stop in text, then its first prefix."""
        a, b = self.starts[r], self.starts[r + 1] - 1
        if a >= b or self.text[b]:
            raise ValueError("Bad paragraph interval")
        return a, b, a - r - 2

    def spans(self) -> Iterator[Check]:
        """Verify availability and give all whole and long witnesses."""
        for r in range(self.count):
            a, b, _ = self.row(r)
            entire, part = self.rows[2 * r : 2 * r + 2]
            offset = self.runs[r]
            if entire:
                yield Check(entire, a, b - a)
            if part:
                if offset + 32 > b - a:
                    raise ValueError("32-match runs beyond paragraph")
                yield Check(part, a + offset, 32)
            elif offset != UNAVAILABLE or (entire and b - a >= 32):
                raise ValueError("Missing shared run")

    def bins(self, lengths: list[array[int]]) -> None:
        """Group six-token witnesses by a contiguous region of training text."""
        for r in range(self.count):
            a, b, first = self.row(r)
            for j in range(a + 1, b - 5):
                p = self.six[first + (j - a - 1)]
                if p:
                    lengths[p // STEP].append((p << 32) | j)
            for j in range(max(a + 1, b - 5), b + 1):
                if self.six[first + (j - a - 1)] != UNAVAILABLE:
                    raise ValueError("Short answer counted as real")

    def confirm(self) -> None:
        """Check every witness against the integer streams in bounded memory."""
        path = self.train / "text"
        size = path.stat().st_size // 4
        six = [array("Q") for _ in range(0, size, STEP)]
        others: list[list[Check]] = [[] for _ in six]
        longest = 6
        for witness in self.spans():
            others[witness.training // STEP].append(witness)
            longest = max(longest, witness.length)
        self.bins(six)
        with path.open("rb") as stream:
            for i, group in enumerate(six):
                lo = STEP * i
                stream.seek(lo * 4)
                train = memoryview(stream.read(4 * (STEP + longest))).cast("I")
                for packed in group:
                    p, j = (packed >> 32) - lo, packed & UNAVAILABLE
                    if train[p : p + 6] != self.text[j : j + 6]:
                        raise ValueError("Six-token witness differs")
                for at, j, n in others[i]:
                    p = at - lo
                    if train[p : p + n] != self.text[j : j + n]:
                        raise ValueError("Paragraph witness differs")
        print("confirmed spans", sum(map(len, others)), "sixes", sum(map(len, six)))

    def literal(self) -> int:
        """Check all presences and absences using the one-site suffix writer."""
        path = self.root / "prose" / "literal" / (self.split + ".one")
        widths = numbers(path)[::8]
        if len(widths) != len(self.six) or path.stat().st_size != 32 * len(self.six):
            raise ValueError("Wrong number of literal records")
        for r in range(self.count):
            a, b, first = self.row(r)
            n = b - a
            local = widths[first : first + n]
            if bool(self.rows[2 * r]) != (local[-1] == n):
                raise ValueError(f"Whole paragraph disagrees at {r}")
            if bool(self.rows[2 * r + 1]) != (max(local) >= 32):
                raise ValueError(f"Shared run disagrees at {r}")
            for k in range(n - 6):
                if bool(self.six[first + k]) != (local[k + 6] >= 6):
                    raise ValueError(f"Six-token verdict disagrees at {r}, {k}")
        return len(widths)

    def width(self, index: Index, a: int, b: int) -> bool:
        """Check an independent lookup using simultaneous positional evidence."""
        data = self.text[a:b]
        return max(data) < len(index.words) and index.contains(data)

    def pilot(self) -> None:
        """Replay the entire pilot with the original triple-position index."""
        index = Index(self.train)
        for r in range(self.count):
            a, b, first = self.row(r)
            if bool(self.rows[2 * r]) != self.width(index, a, b):
                raise ValueError(f"Whole paragraph disagrees at {r}")
            long = any(self.width(index, j, j + 32) for j in range(a, b - 31))
            if bool(self.rows[2 * r + 1]) != long:
                raise ValueError(f"Shared run disagrees at {r}")
            for k in range(b - a - 6):
                seen = self.width(index, a + k + 1, a + k + 7)
                if bool(self.six[first + k]) != seen:
                    raise ValueError(f"Six-token verdict disagrees at {r}, {k}")
        print("independent pilot comparisons", self.count, len(self.six))

    def sample(self) -> Iterator[Check]:
        """Take every 4,093rd positive per horizon, in reporting order."""
        for i, witness in enumerate(self.spans()):
            if not i % STRIDE:
                yield witness
        observed = 0
        for k, p in enumerate(self.six):
            if p not in {0, UNAVAILABLE}:
                if not observed % STRIDE:
                    # Each reporting index omits the End of each preceding row.
                    lo, hi = 0, self.count
                    while lo + 1 < hi:
                        mid = (lo + hi) // 2
                        if self.starts[mid] - mid - 2 > k:
                            hi = mid
                        else:
                            lo = mid
                    yield Check(p, k + lo + 3, 6)
                observed += 1

    def raw(self) -> None:
        """Read sampled positive occurrences in the original tokenized prose."""
        train = numbers(self.train / "starts")
        locations = self.root / "links"
        n = 0
        with (
            Paragraphs("train", locations) as full,
            Paragraphs(self.split, locations) as held,
        ):
            for p, i, length in sorted(self.sample()):
                a = bisect_right(train, p) - 1
                b = bisect_right(self.starts, i) - 1
                u, v = p - train[a], i - self.starts[b]
                first = full.text(a).casefold().split()[u : u + length]
                second = held.text(b).casefold().split()[v : v + length]
                if first != second or len(first) != length:
                    raise ValueError("The raw paragraph spans differ")
                n += 1
        print("raw spans", n)

    def summary(self) -> None:
        """Report exposed and absent sixes separately by paragraph overlap."""
        exact: set[int] = set()
        path = self.root / "links" / (self.split + ".repeats.tsv")
        if path.exists():
            with path.open(encoding="utf-8") as f:
                exact = {int(r) for r, j, _, _ in map(str.split, f) if int(j) >= 0}
        counts: dict[str, Counter[str]] = {}
        for r in range(self.count):
            a, b, first = self.row(r)
            n = b - a
            rows = ["all"]
            whole, run = self.rows[2 * r : 2 * r + 2]
            if r in exact:
                if not whole:
                    raise ValueError("Known complete row missing")
                rows.append("same_edges")
            if whole:
                rows.append("whole")
                if n < 32:
                    rows.append("short_whole")
            if run:
                rows.append("run")
            if not whole and not run:
                rows.append("clear")
            available = max(n - 6, 0)
            absent = sum(not p for p in self.six[first : first + available])
            for name in rows:
                c = counts.setdefault(name, Counter())
                c["rows"] += 1
                c["prefixes"] += n
                c["available"] += available
                c["absent"] += absent
        print("panel rows prefixes available absent")
        for name, c in sorted(counts.items()):
            print(name, c["rows"], c["prefixes"], c["available"], c["absent"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--literal", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    root_dir = ROOT / "prose" / "pilot" if args.pilot else ROOT
    checks = Records(root_dir, args.split)
    if args.literal:
        print("checked suffix widths", checks.literal())
    else:
        checks.confirm()
        if args.pilot:
            checks.pilot()
        else:
            checks.raw()
        checks.summary()
