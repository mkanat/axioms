"""Repeat the Brown usage comparisons with exact adjacency sets from larger texts."""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from .recenter import evaluate
from .run import DATA, FORM, examples, report

if TYPE_CHECKING:
    from pathlib import Path

    from .run import Decisions, Example, Row, Scores


class Profile(NamedTuple):
    """Alternative sets for one use, each encoded as a bitset."""

    left: int
    right: int
    reversed_left: int
    reversed_right: int
    joint: int
    reversed_joint: int


class Stream:
    """Retain only adjacent columns queried by Brown, with one bit per distinct filler."""

    def __init__(self, frames: set[tuple[str, str]]) -> None:
        """Preselect the requested origin names without consulting judgments."""
        self.columns: dict[
            bytes, tuple[bytearray, bytearray, dict[bytes, bytearray]]
        ] = {}
        self.ids: dict[bytes, int] = {}
        for left, right in frames:
            for a, b in ((left, right), (right, left)):
                _, _, partners = self.columns.setdefault(
                    a.encode(), (bytearray(), bytearray(), {})
                )
                partners[b.encode()] = bytearray()

    def record(self, bits: bytearray, token: bytes) -> None:
        """Assign a stable bit to a newly observed alternative."""
        i = self.ids.setdefault(token, len(self.ids))
        byte = i // 8
        if byte >= len(bits):
            bits.extend(bytes(byte + 1 - len(bits)))
        bits[byte] |= 1 << (i % 8)

    def observe(self, tokens: list[bytes]) -> None:
        """Keep preceding and following alternatives separate within each row."""
        for i, mass in enumerate(tokens):
            if (pair := self.columns.get(mass)) is not None:
                if i:
                    self.record(pair[0], tokens[i - 1])
                if i + 1 < len(tokens):
                    self.record(pair[1], tokens[i + 1])
                if (
                    i + 2 < len(tokens)
                    and (joint := pair[2].get(tokens[i + 2])) is not None
                ):
                    self.record(joint, tokens[i + 1])

    def profile(self, word: str, context: Row) -> Profile:
        """Return the two alternative sets and their direction controls."""
        i = self.ids.get(word.encode())
        keep = ~(1 << i) if i is not None else -1
        left, right = context[-1].encode(), context[1].encode()
        before_left, after_left, following = self.columns[left]
        before_right, after_right, mirrored = self.columns[right]
        return Profile(
            int.from_bytes(after_left, "little") & keep,
            int.from_bytes(before_right, "little") & keep,
            int.from_bytes(before_left, "little") & keep,
            int.from_bytes(after_right, "little") & keep,
            int.from_bytes(following[right], "little") & keep,
            int.from_bytes(mirrored[left], "little") & keep,
        )


def overlap(x: int, y: int) -> Fraction:
    """Compare two bitsets by the fraction of their union that they share."""
    return Fraction((x & y).bit_count(), (x | y).bit_count() or 1)


def width(x: int, y: int) -> Fraction:
    """Ignore identity and compare only set sizes."""
    a, b = x.bit_count(), y.bit_count()
    return Fraction(min(a, b), max(1, a, b))


def compare(a: Profile, b: Profile) -> Scores:
    """Compare separate, intersected and same-row alternatives with controls."""
    first, second = a.left & a.right, b.left & b.right
    return (
        (overlap(a.left, b.left) + overlap(a.right, b.right)) / 2,
        (width(a.left, b.left) + width(a.right, b.right)) / 2,
        (
            overlap(a.reversed_left, b.reversed_left)
            + overlap(a.reversed_right, b.reversed_right)
        )
        / 2,
        overlap(first, second),
        width(first, second),
        overlap(a.reversed_left & a.reversed_right, b.reversed_left & b.reversed_right),
        overlap(a.joint, b.joint),
        width(a.joint, b.joint),
        overlap(a.reversed_joint, b.reversed_joint),
    )


def break_ties(pairs: dict[tuple[int, int], Scores]) -> None:
    """Add one decision using independent intersection only on same-row ties."""
    # Comparing the ordered pair (joint, intersection) gives exactly this rule.
    order = sorted({(s[6], s[3]) for s in pairs.values()})
    rank = {value: i for i, value in enumerate(order)}
    for key, s in pairs.items():
        pairs[key] = (*s, rank[(s[6], s[3])])


def checkpoint(
    stream: Stream, tests: dict[str, list[Example]], tokens: int, dropped: int
) -> None:
    """Evaluate fixed test questions without feeding answers back into training."""
    print(
        "tokens", tokens, "distinct fillers", len(stream.ids), "rows omitted", dropped
    )
    print(
        "sample words triples separate widths reversed intersection widths reversed joint widths reversed joint_then_intersection (score/ties)"
    )
    groups: dict[str, list[Decisions]] = defaultdict(list)
    independent = joint = 0
    for word, items in tests.items():
        cases = [t for t in items if t.reading("agreed") in "ab"]
        profiles = [stream.profile(word, t.context) for t in cases]
        for profile in profiles:
            both = profile.left & profile.right
            if profile.joint & ~both:
                raise ValueError(
                    "An observed row must satisfy both single-origin constraints"
                )
            independent += bool(both)
            joint += bool(profile.joint)
        pairs: dict[tuple[int, int], Scores] = {}
        for i, j in combinations(range(len(cases)), 2):
            pairs[(i, j)] = pairs[(j, i)] = compare(profiles[i], profiles[j])
        break_ties(pairs)
        full, apart = evaluate(cases, pairs)
        for scheme, directions in (("all", full), ("disjoint", apart)):
            if all(group.n for group in directions):
                if scheme == "disjoint":
                    report(word, directions, 10)
                family = "form" if word in FORM else "other"
                groups[scheme].extend(directions)
                groups[f"{scheme}_{family}"].extend(directions)
    for name, results in groups.items():
        report(name, results, 10)
    print(
        "nonempty among agreed uses",
        independent,
        "independent",
        joint,
        "joint",
        flush=True,
    )
    print(flush=True)


def run(path: Path) -> None:
    """Measure complete-row prefixes and the full training file."""
    tests = examples()
    stream = Stream(
        {(t.context[-1], t.context[1]) for group in tests.values() for t in group}
    )
    forbidden = set((DATA / "test.txt").read_bytes().splitlines(keepends=True))
    mark = 1_000_000
    total = last = dropped = 0
    with path.open("rb") as source:
        for line in source:
            if line in forbidden:
                dropped += 1
                continue
            tokens = line.split()
            total += len(tokens)
            stream.observe(tokens)
            if total >= mark:
                checkpoint(stream, tests, total, dropped)
                last = total
                while mark <= total:
                    mark *= 10
    if total != last:
        checkpoint(stream, tests, total, dropped)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("brown", "wiki", "pg19"))
    run(DATA.parent / parser.parse_args().corpus / "train.txt")
