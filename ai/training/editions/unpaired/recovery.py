"""Restore editorial keys after discovery. Explain gains and losses separately."""

from __future__ import annotations

from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.overlap import letters
from ai.training.editions.unpaired.align.audit import changes
from ai.training.editions.unpaired.align.run import CONDITIONS as DISCOVERED
from ai.training.editions.unpaired.align.run import CORE
from ai.training.editions.unpaired.cohort import OUT, PILOT, selection
from ai.training.editions.unpaired.controls import (
    CONDITIONS,
    DIRECT,
    Inventories,
    load,
)
from ai.training.editions.unpaired.references import Truth

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.editions.unpaired.align.audit import Change
    from ai.training.editions.unpaired.cohort import Words
    from ai.training.editions.unpaired.controls import Slot, Slots


class Recovery(NamedTuple):
    """Count unique address hits and ambiguous wording matches separately."""

    n: int
    distinct: int
    offered: int
    sources: int
    targets: int
    ambiguous: int
    hits: int
    possible: int
    same_book: int
    same_chapter: int


class Adjudicator:
    """Separate the external evidence from the two unlabelled inventories."""

    def __init__(self, data: Inventories, truth: Truth) -> None:
        """Count repeated wordings before consulting the selected pairs."""
        self.data = data
        self.truth = truth
        self.a, self.b = Counter(data.left), Counter(data.right)
        self.oracle = truth.pairs()
        self.expected = self.texts(self.oracle)
        self.distinct = sum(not self.repeated(z) for z in self.oracle)

    def repeated(self, slot: Slot) -> bool:
        """Check whether either endpoint is indistinguishable from another passage."""
        i, j = slot
        return self.a[self.data.left[i]] > 1 or self.b[self.data.right[j]] > 1

    def texts(self, pairs: Slots) -> Counter[tuple[Words, Words]]:
        """Count each occurrence in repeated texts."""
        return Counter((self.data.left[i], self.data.right[j]) for i, j in pairs)

    def correct(self, slot: Slot) -> bool:
        """Require a match verified without resolving any tie."""
        i, j = slot
        return not self.repeated(slot) and self.truth.left[i] == self.truth.right[j]

    def counts(self, pairs: Slots) -> Recovery:
        """Use multiplicities for the second, duplicate-permitting score."""
        t = self.truth
        hits = ambiguous = same_book = same_chapter = 0
        for i, j in pairs:
            if self.repeated((i, j)):
                ambiguous += 1
                continue
            x, y = t.rows[t.left[i]].ref, t.rows[t.right[j]].ref
            if x == y:
                hits += 1
            else:
                same_book += x.book == y.book
                same_chapter += x[:2] == y[:2]
        possible = (self.texts(pairs) & self.expected).total()
        if not hits <= possible <= hits + ambiguous:
            raise ValueError("Unexpected multiplicity in text matching")
        return Recovery(
            len(t.rows),
            self.distinct,
            len(pairs),
            len({i for i, _ in pairs}),
            len({j for _, j in pairs}),
            ambiguous,
            hits,
            possible,
            same_book,
            same_chapter,
        )


def groups(data: Inventories, oracle: Slots) -> dict[Slot, str]:
    """Classify true pairs by how many shared spellings can supply rare origins."""
    left, right = (
        Counter(w for row in side for w in set(letters(row))) for side in data
    )
    n = max(len(data.left), len(data.right))
    rare = {w for w, count in (left | right).items() if count * 32 <= n}
    result: dict[Slot, str] = {}
    for i, j in oracle:
        shared = set(data.left[i]) & set(data.right[j]) & rare
        result[(i, j)] = ("none", "one", "many")[min(2, len(shared))]
    return result


class Coverage(NamedTuple):
    """Account for every true pair, including those with neither end selected."""

    n: int
    ambiguous: int
    matched: int
    both_wrong: int
    left_only: int
    right_only: int
    neither: int


def coverage(auth: Adjudicator, subset: Slots, pairs: Slots) -> Coverage:
    """Find both endpoints of each missing pairing in the selected set."""
    offered = set(pairs)
    x, y = {i for i, _ in pairs}, {j for _, j in pairs}
    missed: Counter[tuple[bool, bool]] = Counter()
    ambiguous = matched = 0
    for i, j in subset:
        if auth.repeated((i, j)):
            ambiguous += 1
        elif (i, j) in offered:
            matched += 1
        else:
            missed[(i in x, j in y)] += 1
    return Coverage(
        len(subset),
        ambiguous,
        matched,
        missed[(True, True)],
        missed[(True, False)],
        missed[(False, True)],
        missed[(False, False)],
    )


class Transition(NamedTuple):
    """Count a changed proposal and its agreement with the external address."""

    n: int
    hits: int
    few: int
    none: int
    changed: int
    distant: int
    untouched: int
    untouched_none: int


def transitions(
    auth: Adjudicator, cases: list[Change], left: set[int], right: set[int]
) -> Transition:
    """Among true changed pairs check literal eligibility and new positions used."""
    actual = [c for c in cases if auth.correct((c.left, c.right))]
    fresh = [c for c in actual if c.left not in left and c.right not in right]
    return Transition(
        len(cases),
        len(actual),
        sum(c.narrow < 2 for c in actual),
        sum(c.narrow == 0 for c in actual),
        sum(c.added > 0 for c in actual),
        sum(c.distant > 0 for c in actual),
        len(fresh),
        sum(c.narrow == 0 for c in fresh),
    )


def movements(
    auth: Adjudicator, align: Path, totals: dict[str, Recovery]
) -> Iterator[tuple[str, str, str, Transition]]:
    """Check that rediscovery explains exactly the change at each stage."""
    records = list(changes(align))
    left: set[int] = set()
    right: set[int] = set()
    for before, after in pairwise(CORE):
        for i, j in load(align / f"{before}.ids"):
            left.add(i)
            right.add(j)
        delta = size = 0
        for event, sign in (("gain", 1), ("loss", -1)):
            selected = [r for r in records if r.event == event and r.stage == after]
            result = transitions(auth, selected, left, right)
            size += sign * result.n
            delta += sign * result.hits
            yield after, event, "all", result
            for cause in sorted({r.cause for r in selected}):
                subset = [r for r in selected if r.cause == cause]
                yield after, event, cause, transitions(auth, subset, left, right)
        if (
            totals[after].hits - totals[before].hits != delta
            or totals[after].offered - totals[before].offered != size
        ):
            raise ValueError("Unexplained changes during rediscovery")


def table(
    path: Path, header: tuple[str, ...], rows: Iterable[tuple[object, ...]]
) -> None:
    """Keep compact tables for comparison on a fresh run."""
    with path.open("w", encoding="utf-8") as out:
        print(*header, sep="\t", file=out)
        for row in rows:
            if len(row) != len(header):
                raise ValueError(f"Missing column in {path}")
            print(*row, sep="\t", file=out)


def results(pairs: tuple[str, ...], out: Path = OUT) -> None:
    """Use a single discovery for the two subsequent writing directions."""
    stage = "pilot" if pairs == PILOT else "test"
    scores: list[tuple[object, ...]] = []
    totals: dict[str, Recovery] = {}
    reach: list[tuple[object, ...]] = []
    events: list[tuple[object, ...]] = []
    for pair in pairs:
        root = out / pair
        data = Inventories.open(root)
        auth = Adjudicator(data, Truth.restore(pair, data))
        bands = groups(data, auth.oracle)
        other = tuple(s for s in CONDITIONS if s not in DIRECT)
        for name in (*DISCOVERED, *other):
            location = "align" if name in DISCOVERED else "slots"
            offered = load(root / location / f"{name}.ids")
            totals[name] = auth.counts(offered)
            scores.append((pair, name, *totals[name]))
            if name not in CORE:
                continue
            for group in ("all", "none", "one", "many"):
                selected = [z for z, g in bands.items() if group in {"all", g}]
                counts = coverage(auth, selected, offered)
                if group == "all" and counts.matched != totals[name].hits:
                    raise ValueError("True coverage and selected hits disagree")
                reach.append((pair, name, group, *counts))
        for name, event, cause, change in movements(auth, root / "align", totals):
            events.append((pair, name, event, cause, *change))
        print(pair, totals["second"], flush=True)
    table(
        out / f"{stage}.pairings.tsv",
        ("pair", "condition", *Recovery._fields),
        scores,
    )
    table(
        out / f"{stage}.coverage.tsv",
        ("pair", "condition", "shared", *Coverage._fields),
        reach,
    )
    table(
        out / f"{stage}.changes.tsv",
        ("pair", "condition", "event", "cause", *Transition._fields),
        events,
    )


if __name__ == "__main__":
    results(selection(__doc__))
