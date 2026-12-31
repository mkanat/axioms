"""Compare candidate paths to positions that other letters have already supplied."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.collect import sign
from ai.training.initials.controls import marked
from ai.training.initials.inventory import BACK
from ai.training.initials.realign.paths import WORK

if TYPE_CHECKING:
    from ai.training.initials.collect import Words
    from ai.training.initials.realign.paths import Paths

type Rows = Counter[tuple[str, str]]
type Selection = dict[str, str]


class Grid:
    """Store exact position counts at every extent preceding the open mark."""

    def __init__(self, rows: Rows) -> None:
        """Keep every suffix of the aligned positions, including the empty suffix."""
        self.columns: dict[str, Counter[str]] = defaultdict(Counter)
        for (shape, mask), n in rows.items():
            for start in range(len(shape) + 1):
                self.columns[shape[start:]][mask] += n

    def decide(self, shape: str, options: Paths, *, exact: bool = False) -> str:
        """Prefer the most witnesses in the longest matching column. Ties go right."""
        for begin in range(1 if exact else len(shape) + 1):
            column = self.columns.get(shape[begin:])
            if not column:
                continue
            best = options[0]
            count = 0
            for mask in options:
                if column[mask] > count:
                    best = mask
                    count = column[mask]
            if count:
                return best
        return options[0]


def leftmost(options: Paths) -> str:
    """Begin at the earliest possible word, then take each next letter in order."""
    return max(options, key=lambda m: (len(m), m))


def base(prior: Words, options: Paths, omitted: set[str]) -> Selection:
    """Use only order, case, or the tendency for an interior word to be skipped."""
    capitals = {}
    retained = {}
    without = {}
    for mask in options:
        aligned = [
            x for x, b in zip(prior[-len(mask) :], mask, strict=True) if b == "1"
        ]
        capitals[mask] = sum(sign(w) == "U" for w in aligned)
        without[mask] = sum(w != "of" for w in aligned)
        retained[mask] = sum(w not in omitted for w in aligned)
    return {
        "near": options[0],
        "far": leftmost(options),
        "caps": max(options, key=capitals.__getitem__),
        "of": max(options, key=without.__getitem__),
        "keep": max(options, key=retained.__getitem__),
        "both": max(options, key=lambda m: (retained[m], capitals[m])),
    }


def reverse_shape(shape: str) -> str:
    """Keep Start and the final word in place but reverse all earlier signs."""
    return (shape[-2::-1].rstrip("_") + shape[-1]).rjust(BACK, "_")


def seed_choices(
    prior: Words, options: Paths, omitted: set[str], tables: dict[str, Grid]
) -> Selection:
    """Compare alignments of known case and witnessed omission positions."""
    key = marked(prior, omitted)
    single = tables["single"]
    return {
        **base(prior, options, omitted),
        "global": single.decide("", options),
        "case": tables["case"].decide(marked(prior, set()), options),
        "reversed": single.decide(reverse_shape(key), options),
        "four": single.decide(key[-4:], options),
        "exact": single.decide(key, options, exact=True),
        "single": single.decide(key, options),
        "spellings": tables["spellings"].decide(key, options),
    }


def save(tag: str, rows: Rows) -> None:
    """Keep all cell counts in deterministic order."""
    with (WORK / (tag + ".cells")).open("w", encoding="utf-8") as f:
        for (s, m), n in sorted(rows.items()):
            f.write(f"{s}\t{m}\t{n}\n")


def load(tag: str) -> Rows:
    """Load complete cells, leaving any shorter comparisons to the caller."""
    counts: Rows = Counter()
    with (WORK / (tag + ".cells")).open(encoding="utf-8") as f:
        for line in f:
            shape, mask, n = line.split()
            counts[(shape, mask)] = int(n)
    return counts
