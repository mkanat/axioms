"""Recount observations by simple forward search in the independently rebuilt draws."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.run import home
from ai.training.prose.scale.reach.facts import BITS, PAIR, POOLS, SEGMENT, A, B, Facts
from ai.training.prose.scale.reach.questions import MISSING, PROBE, work
from ai.training.prose.scale.reach.run import check
from ai.training.prose.scale.shared import folder

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.prose.live.names import Words


class Trial(NamedTuple):
    """One explicit short query, the earlier rows and stored answers."""

    n: int
    before: tuple[Words, ...]
    y: Words
    saved: Facts

    @property
    def c(self) -> Words:
        """Retain only the final visible spelling origins."""
        return self.before[-1][-5:]


def requests(base: Path, split: str, *, pilot: bool) -> Iterator[Trial]:
    """Read every pilot check, or a deterministic 1/128 of complete real openings."""
    path = work(base, split)
    held = base / "prose" / split
    words = memoryview(mapped(held / "text")).cast("I")
    starts = memoryview(mapped(held / "starts")).cast("I")
    pages = memoryview(mapped(held / "pages")).cast("I")
    pairs = mapped(path / "pairs")
    runs = mapped(path / "segments")
    for i, data in enumerate(PROBE.iter_unpack(mapped(path / "probes"))):
        n, r, k, *raw = map(int, data)
        if (
            not pilot
            and hashlib.sha256(f"reach.audit.{n}".encode("ascii")).digest()[0] >= 2
        ):
            continue
        a = r
        while a and pages[a - 1] == pages[r]:
            a -= 1
        prior = tuple(tuple(words[starts[j] : starts[j + 1]]) for j in range(a, r))
        prefix = tuple(words[starts[r] : starts[r] + k])
        saved = Facts(
            *PAIR.unpack_from(pairs, i * PAIR.size),
            *SEGMENT.unpack_from(runs, i * SEGMENT.size),
        )
        yield Trial(n, (*prior, prefix), tuple(x for x in raw if x != MISSING), saved)


class Wanted:
    """Restrict storage to questions actually checked, before any search."""

    def __init__(self, items: Iterable[Trial]) -> None:
        """Keep each ordered pair with both directions represented."""
        self.words: set[int] = set()
        self.runs: set[Words] = set()
        self.ends: dict[int, set[int]] = {}
        for t in items:
            w = t.c + t.y
            self.words.update(w)
            self.runs.update((t.c, t.y, w, w[len(t.c) - 1 :]))
            for j in range(len(t.c), len(w)):
                self.runs.add(w[max(0, j - 2) : j + 1])
                for x in w[:j]:
                    self.ends.setdefault(x, set()).add(w[j])
                    self.ends.setdefault(w[j], set()).add(x)
        self.widths: dict[int, set[int]] = {}
        for s in self.runs:
            self.widths.setdefault(s[0], set()).add(len(s))


class Found:
    """Independent positive offsets and intact runs. Keep zero only where supplied."""

    def __init__(self, w: Wanted, rows: Iterable[Words]) -> None:
        """Search each row from the beginning without posting lists or precomputed cells."""
        self.words: set[int] = set()
        self.runs: set[Words] = set()
        self.spans: dict[tuple[int, int], int] = {}
        for row in rows:
            for i, x in enumerate(row):
                if x not in w.words:
                    continue
                self.words.add(x)
                for width in w.widths.get(x, ()):
                    if width <= len(row) - i:
                        s = row[i : i + width]
                        if s in w.runs:
                            self.runs.add(s)
                ends = w.ends.get(x)
                if ends:
                    for d, y in enumerate(row[i + 1 : i + 11], 1):
                        if y in ends:
                            self.spans[(x, y)] = self.spans.get((x, y), 0) | 1 << d


def direct(q: Trial, sources: tuple[Found, ...]) -> tuple[bool, ...]:
    """Test each condition against this source combination from scratch."""
    c = q.c
    w = c + q.y

    def intact(seq: Words) -> bool:
        return any(seq in s.runs for s in sources)

    def offsets(x: int, y: int) -> int:
        values = 0
        for s in sources:
            values |= s.spans.get((x, y), 0)
        return values

    mass = all(any(x in s.words for s in sources) for x in q.y)
    context = all(any(x in s.words for s in sources) for x in c)
    adjacent = internal = forward = back = either = near = triples = True
    for j in range(len(c), len(w)):
        adjacent &= bool(offsets(w[j - 1], w[j]) & 2)
        triples &= intact(w[max(0, j - 2) : j + 1])
        for i, x in enumerate(w[:j]):
            later = offsets(x, w[j])
            yes = bool(later & (1 << (j - i)))
            if i >= len(c):
                internal &= yes
            else:
                no = bool(offsets(w[j], x) & (1 << (j - i)))
                forward &= yes
                back &= no
                either &= yes or no
                near &= bool(later & ((1 << len(w)) - 1))
    return (
        mass,
        mass and context,
        adjacent,
        internal and mass,
        forward,
        back,
        either,
        near,
        bool(offsets(c[-1], q.y[0]) & 2),
        intact(c),
        intact(q.y),
        intact(w[len(c) - 1 :]),
        intact(w),
        triples,
    )


def lexicon(base: Path, w: Wanted) -> dict[bytes, int]:
    """Reverse only the global spellings in these checks, independent of subset IDs."""
    with (base / "links" / "index" / "words").open("rb") as f:
        return {line: i for i, line in enumerate(f) if i in w.words or i == 0}


def rebuilt(path: Path, lookup: dict[bytes, int]) -> Iterator[Words]:
    """Read raw-text rebuilds by local spelling, preserving all intervening positions."""
    folder_here = path / "links" / "index"
    with (folder_here / "words").open("rb") as f:
        ids = [lookup.get(line, MISSING) for line in f]
    if ids[0] != 0:
        raise ValueError("Missing End identity")
    starts = memoryview(mapped(folder_here / "starts")).cast("I")
    words = memoryview(mapped(folder_here / "text")).cast("I")
    for i in range(len(starts) - 1):
        row = tuple(ids[x] for x in words[starts[i] : starts[i + 1]])
        if not row or row[-1] or 0 in row[:-1]:
            raise ValueError("Wrong paragraph boundary")
        yield row


def source_sets(w: Wanted, base: Path, *, pilot: bool) -> dict[str, tuple[Found, ...]]:
    """Derive the pooled references from two distinctly renumbered text streams."""
    numbers = lexicon(base, w)
    compact = folder(base) / "compact"
    sets: dict[str, tuple[Found, ...]] = {}
    for a, b, pool in zip(A, B, POOLS, strict=True):
        left = Found(w, rebuilt(compact / a, numbers))
        right = Found(w, rebuilt(compact / b, numbers))
        sets[a] = (left,)
        sets[b] = (right,)
        sets[pool] = (left, right)
        if not pilot:
            break
    return sets


def confirm(
    items: list[Trial], sets: dict[str, tuple[Found, ...]]
) -> Counter[tuple[str, str, bool]]:
    """Compare every signed and one-site verdict, including negative answers."""
    tally: Counter[tuple[str, str, bool]] = Counter()
    for t in items:
        given = Found(Wanted([t]), t.before)
        targets = {**sets, "h": (given,)}
        for name, sources in sets.items():
            if name + "+h" in BITS:
                targets[name + "+h"] = (*sources, given)
        for name, sources in targets.items():
            result = direct(t, sources)
            for field, actual, mask in zip(Facts._fields, result, t.saved, strict=True):
                if actual != bool(mask & BITS[name]):
                    raise ValueError((t.n, t.c, t.y, name, field, actual, mask))
                tally[(name, field, actual)] += 1
    return tally


def run(base: Path, split: str, *, pilot: bool) -> None:
    """Write a small table after an exact agreement check on the selected records."""
    path = work(base, split)
    check(base, split, path, scanned=True)
    items = list(requests(base, split, pilot=pilot))
    if not items:
        raise ValueError("No checks selected")
    sets = source_sets(Wanted(items), base, pilot=pilot)
    tally = confirm(items, sets)
    with (path / "audit.tsv").open("w", encoding="ascii", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(("draw", "field", "n", "present", "absent"))
        for name, field in sorted({(name, field) for name, field, _ in tally}):
            yes = tally[(name, field, True)]
            no = tally[(name, field, False)]
            if yes + no != len(items):
                raise ValueError("Incomplete direct check")
            out.writerow((name, field, len(items), yes, no))
    print(len(items), "probes", sum(tally.values()), "direct verdicts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev for pilot")
    run(home(pilot=args.pilot), args.split, pilot=args.pilot)
