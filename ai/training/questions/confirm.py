"""Test whether movement and spelling evidence can choose a return point together."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.questions.conditions import Restrictions
from ai.training.questions.discover import PREFIX
from ai.training.questions.families import Family, read
from ai.training.questions.family import fold
from ai.training.questions.panel import WORK, evaluate, pool, priority
from ai.training.questions.run import Observations
from ai.training.questions.separate import (
    Compare,
    Discover,
    align,
    controlled,
    expand,
    mix,
    ranked,
)
from ai.training.questions.study import predict

if TYPE_CHECKING:
    from ai.training.questions.panel import Item, Words


class Openings(NamedTuple):
    """Initial movers, their separate expansion and two frequent insertions."""

    evidence: Discover
    other: str

    @property
    def markers(self) -> set[str]:
        """Combine candidates only after selecting them in their respective searches."""
        return {self.evidence.x, self.evidence.y, self.other}


def find(book: Observations, tests: Restrictions) -> Openings:
    """Add the next most frequent pure insertion as a transfer test."""
    extensions = tests.extensions(book.mobile)
    joined, inserted = align(extensions, book.openings)
    x, y = ranked(joined)[0], ranked(inserted)[0]
    third = max(sorted(set(inserted) - {x, y}), key=lambda tok: inserted[tok].total())
    print("Expansion", x, "insertion", y, "new", third)
    return Openings(Discover(set(extensions), x, y), third)


def cut(seq: Words, book: Observations) -> int:
    """Reserve one following word and choose the longest known opening."""
    return next(
        (
            j
            for j in range(min(PREFIX + 1, len(seq) - 3), 1, -1)
            if seq[1:j] in book.openings
        ),
        0,
    )


def excluded(names: tuple[str, ...]) -> set[str]:
    """Use only the component IDs from previous runs."""
    used = set()
    for name in names:
        with (WORK / f"full-{name}.tsv").open(encoding="utf-8", newline="") as f:
            used.update(r["component"] for r in csv.DictReader(f, delimiter="\t"))
    return used


def natural(book: Observations, masses: Openings) -> list[Item]:
    """Take every available new question with an insertion, plus controls."""
    prior = excluded(("dev", "repeat"))
    marked = []
    other = []
    for item in pool("dev")["tell"]:
        if item.group in prior:
            continue
        s = fold(item.text)
        p = cut(s, book)
        if p and s[0] in book.mobile:
            (marked if s[p] in masses.markers else other).append(item)
    print("Natural", len(marked), "other eligible", len(other))
    if not len(marked) <= 480 <= len(marked) + len(other):
        raise ValueError("Unexpected counts")
    selected = (
        marked
        + sorted(other, key=lambda q: priority("confirm/" + q.uid))[: 480 - len(marked)]
    )
    return sorted(selected, key=lambda q: priority("confirm/side/" + q.uid))


def draw(book: Observations, family: Family, masses: Openings) -> list[Item]:
    """Mix earlier unseen sources and new interventions in separate writing blocks."""
    rows = natural(book, masses)
    trial = masses.evidence._replace(y=masses.other)
    altered = mix(
        controlled(book, family, trial, skip=excluded(("separate",)), limit=120)
    )
    sample = []
    for start in (0, 240):
        block = rows[start : start + 240] + altered[start : start + 240]
        sample.extend(sorted(block, key=lambda q: priority("confirm/order/" + q.uid)))
    return sample


def moved(seq: Words, p: int) -> Words:
    """Return H after the words preceding the indicated site."""
    return (*seq[1:p], seq[0], *seq[p:-1], ".")


class Confirm(Compare):
    """Compare original, unrestricted and selected applications of the direct return."""

    def __init__(
        self, sample: list[Item], masses: Openings, tests: Restrictions
    ) -> None:
        """Hold the family condition constant in every output."""
        super().__init__(sample, masses.evidence, tests)
        self.masses = masses

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Check the entries actually used to select the initial word's role."""
        s = fold(words)
        book = self.writer.writer.book
        raw = self.writer.writer.change(s)
        previous = expand(s, book, self.evidence) or raw
        p = cut(s, book)
        mover = s[0] in self.writer.writer.moving
        match = bool(p and s[p] in self.masses.markers)
        direct = moved(s, p) if p else previous
        candidates = {
            "original": raw,
            "previous": previous,
            "every_head": direct if match else previous,
            "first": moved(s, 2) if mover else previous,
            "all_openings": direct if mover else previous,
            "selected": direct if mover and match else previous,
        }
        return {
            name: self.tests.choices(s, out, self.exchange(s, out))["realigned"]
            for name, out in candidates.items()
        }


def main() -> None:
    """Generate the new reading sheets or check the returned answers."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    book = Observations("full")
    family = Family(read(), book.usage)
    tests = Restrictions(family)
    masses = find(book, tests)
    sample = draw(book, family, masses)
    if not args.collect:
        predict(sample, Confirm(sample, masses, tests), WORK / "full-confirm.tsv")
    evaluate("confirm", sample, collect=args.collect, blind_ids=True)


if __name__ == "__main__":
    main()
