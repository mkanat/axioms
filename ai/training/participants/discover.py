"""Align two end Collections and find recurring changes around the same middle."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.participants.extract import OUT, SOURCES

if TYPE_CHECKING:
    from pathlib import Path

type Middle = bytes
type Markers = tuple[bytes, bytes]
type Pair = tuple[bytes, bytes]
type Matches = dict[tuple[bool, Markers], Counter[Middle]]


class Order(NamedTuple):
    """Keep both directions and the two sets of interior positions."""

    before: bytes
    after: bytes
    exchanged: Counter[Middle]
    fixed: Counter[Middle]

    def display(self) -> str:
        """Display a hole in the observed order of the new interior words."""
        return b" ".join((self.before, b"_", self.after)).strip().decode("ascii")

    def score(self) -> tuple[int, int]:
        """Count distinct middle Masses, then distinct triple witnesses."""
        return len(self.exchanged), self.exchanged.total()

    def contrast(self) -> tuple[int, int]:
        """Discount middle Masses that occur with the unchanged endpoint order."""
        return (len(self.exchanged) - len(self.fixed), len(self.exchanged))

    def long(self, word: bytes) -> bytes:
        """Put a Mass at the aligned origin."""
        return b" ".join((self.before, word, self.after)).strip()


def orders(matches: Matches) -> list[Order]:
    """Compare exchange evidence and unchanged order on the same markers."""
    return sorted(
        [
            Order(left, right, counts, matches.get((False, (left, right)), Counter()))
            for (swapped, (left, right)), counts in matches.items()
            if swapped
        ],
        key=lambda x: (x.score(), x.display()),
        reverse=True,
    )


def join(source: Path, output: Path) -> Matches:
    """Retain the first pair of witnesses to each distinct positional agreement."""
    short: dict[bytes, bytes] = {}
    with source.open("rb") as stream:
        for line in stream:
            row, _, _, a, word, b = line.rstrip(b"\n").split(b"\t")
            if b" " not in word:
                short.setdefault(b"\t".join((a, word, b)), row)

    print(len(short), "distinct short forms", flush=True)
    matches: Matches = defaultdict(Counter)
    seen: set[bytes] = set()
    with source.open("rb") as stream, output.open("wb") as out:
        for line in stream:
            row, _, _, a, words, b = line.rstrip(b"\n").split(b"\t")
            if b" " not in words:
                continue
            parts = words.split()
            for i, word in enumerate(parts):
                for change, x, y in ((True, b, a), (False, a, b)):
                    key = b"\t".join((x, word, y))
                    if key not in short:
                        continue
                    before, after = b" ".join(parts[:i]), b" ".join(parts[i + 1 :])
                    fields = b"\t".join((b"-" if change else b"+", before, after, key))
                    if fields not in seen:
                        seen.add(fields)
                        matches[(change, (before, after))][word] += 1
                        out.write(b"\t".join((short[key], row, fields)) + b"\n")
    return matches


def read_orders(path: Path) -> list[Order]:
    """Reconstruct the exact counts from the witness pairs."""
    matches: Matches = defaultdict(Counter)
    with path.open("rb") as stream:
        for line in stream:
            _, _, sign, prefix, suffix, _, word, _ = line.rstrip(b"\n").split(b"\t")
            matches[(sign == b"-", (prefix, suffix))][word] += 1
    return orders(matches)


def summarize(priority: list[Order]) -> None:
    """Report both alternative counts for the strongest markers."""
    for order in priority[:10]:
        print(
            order.display(),
            *order.score(),
            len(order.fixed),
            order.fixed.total(),
            order.exchanged.most_common(4),
        )
    distinct = sorted(priority, key=Order.contrast, reverse=True)
    print("Excess", [(o.display(), o.contrast()) for o in distinct[:5]])
    broad = max(priority, key=lambda o: o.exchanged.total())
    print("Most triples", broad.display(), broad.score())
    winner = priority[0]
    print(winner.display(), sorted(k.decode() for k in winner.exchanged))
    print("Letter endings", Counter(w[-2:] for w in winner.exchanged).most_common(12))


def run(name: str) -> None:
    """Use one English training source without titles, authors or links."""
    path = OUT / f"{name}-joins.tsv"
    print(name)
    priority = orders(join(OUT / f"{name}-train.tsv", path))
    if priority != read_orders(path):
        raise ValueError("Unstable counts")
    summarize(priority)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=SOURCES, nargs="+")
    for corpus in parser.parse_args().corpus:
        run(corpus)
