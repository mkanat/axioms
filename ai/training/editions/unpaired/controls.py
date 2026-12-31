"""Carry anonymous passage pairings to the writer, including broken associations."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired.cohort import OUT, read, reverse, selection

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.editions.unpaired.cohort import Words

type Slot = tuple[int, int]
type Slots = list[Slot]
DIRECT = (
    "first",
    "second",
    "third",
    "topic",
    "opposite",
    "rotate",
    "divide",
    "unused",
    "forward",
    "order",
    "words",
    "letters",
)
ANONYMOUS = (*DIRECT, "shuffle", "nearby", "equalfirst", "equalsecond", "random")
REFERENCE = ("oracle", "source", "target", "verified", "quota")
CONDITIONS = (*ANONYMOUS, *REFERENCE)


def load(path: Path) -> Slots:
    """Read independent zero-based row indices, never addresses."""
    with path.open(encoding="ascii") as stream:
        return [(int(i), int(j)) for i, j in (s.split() for s in stream)]


def digest(x: Words, y: Words) -> bytes:
    """Order examples repeatably using just their visible spelling."""
    text = " ".join(x) + "\t" + " ".join(y)
    return hashlib.sha256(text.encode()).digest()


def shuffled_order(pairs: Slots, left: list[Words], right: list[Words]) -> Slots:
    """Use the same order for an association shared between two rounds."""
    return sorted(pairs, key=lambda z: digest(left[z[0]], right[z[1]]))


def rotate(pairs: Slots) -> Slots:
    """Exchange targets cyclically so each row keeps its multiplicity."""
    if len(pairs) < 2:
        raise ValueError("Need at least two pairs to exchange targets")
    return [(i, pairs[(n + 1) % len(pairs)][1]) for n, (i, _) in enumerate(pairs)]


def shuffle(pairs: Slots, left: list[Words], right: list[Words]) -> Slots:
    """Break the pairing while conserving the exact two input multisets."""
    return sorted(rotate(shuffled_order(pairs, left, right)))


def nearby(pairs: Slots, right: list[Words]) -> Slots:
    """Exchange neighboring target texts in length, then spelling order."""
    by_length = sorted(pairs, key=lambda z: (len(right[z[1]]), right[z[1]]))
    result: Slots = []
    pos = 0
    while len(by_length) - pos > 3:
        result.extend(rotate(by_length[pos : pos + 2]))
        pos += 2
    result.extend(rotate(by_length[pos:]))
    return sorted(result)


class Inventories(NamedTuple):
    """Two independently sorted collections of complete folded readings."""

    left: list[Words]
    right: list[Words]

    @classmethod
    def open(cls, root: Path) -> Inventories:
        """Use only the two files that the discovery procedure received."""
        x, y = (list(read(root / f"{side}.txt")) for side in ("left", "right"))
        if x != sorted(x) or y != sorted(y):
            raise ValueError("Expected independently sorted inputs")
        return cls(x, y)

    def swap(self) -> Inventories:
        """Write in reverse from the same accepted associations."""
        return Inventories(self.right, self.left)

    def random(self) -> Slots:
        """Offer every passage in an independent content-based permutation."""
        first = sorted(range(len(self.left)), key=lambda i: digest(self.left[i], ()))
        last = sorted(range(len(self.right)), key=lambda j: digest((), self.right[j]))
        return list(zip(first, last, strict=True))

    def sample(self, pairs: Slots, n: int) -> Slots:
        """Take a fixed quota, ignoring success or failure of any forecast."""
        return shuffled_order(pairs, *self)[:n]

    def save(self, root: Path, name: str, offered: Slots) -> Path:
        """Sort on actual token sequences, including ties in source wording."""
        x, y = self
        ordered = sorted(offered, key=lambda z: (x[z[0]], y[z[1]]))
        if not ordered or len(set(offered)) != len(ordered):
            raise ValueError("Missing or repeated row-index pair")
        for folder in ("pairs", "slots"):
            (root / folder).mkdir(parents=True, exist_ok=True)
        path = root / "pairs" / f"{name}.tsv"
        with (
            path.open("w", encoding="utf-8") as texts,
            (root / "slots" / f"{name}.ids").open("w", encoding="ascii") as slots,
        ):
            for i, j in ordered:
                if i < 0 or j < 0:
                    raise ValueError("Negative text index")
                print(" ".join(x[i]), " ".join(y[j]), sep="\t", file=texts)
                print(i, j, sep="\t", file=slots)
        return path


def variants(root: Path, data: Inventories) -> Iterator[tuple[str, Slots]]:
    """Keep registration and the source of every anonymous condition explicit."""
    for name in DIRECT:
        yield name, load(root / f"{name}.ids")
    first, second = (load(root / f"{name}.ids") for name in ("first", "second"))
    n = min(len(first), len(second))
    yield "shuffle", shuffle(second, *data)
    yield "nearby", nearby(second, data.right)
    yield "equalfirst", data.sample(first, n)
    yield "equalsecond", data.sample(second, n)
    yield "random", data.random()


def exchange(pairs: Iterable[Slot]) -> Slots:
    """Retain every observed link in the opposite direction."""
    return [(j, i) for i, j in pairs]


def anonymous(pair: str, out: Path = OUT) -> None:
    """Prepare both directions without any editorial joins or new pair searches."""
    root = out / pair
    data = Inventories.open(root)
    align = root / "align"
    for name, pairs in variants(align, data):
        path = data.save(root, name, pairs)
        if name in DIRECT and path.read_bytes() != (align / path.name).read_bytes():
            raise ValueError(f"Reordering changed a discovered training file {name}")
        other = load(align / "backward.ids") if name == "forward" else pairs
        data.swap().save(out / reverse(pair), name, exchange(other))
        print(pair, name, len(pairs), len(other), flush=True)


if __name__ == "__main__":
    for subject in selection(__doc__):
        anonymous(subject)
