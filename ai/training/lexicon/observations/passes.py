"""Check direct and recursively acquired links with controls at matched quotas."""

from __future__ import annotations

from collections import defaultdict
from itertools import groupby
from operator import attrgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.derive import CORPORA
from ai.training.lexicon.observations.labels import rows
from ai.training.lexicon.observations.tally import Tally, show

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.observations.labels import Labels, Marks


class Link(NamedTuple):
    """A pair's training-only evidence, acquisition pass and evaluation flags."""

    x: str
    y: str
    step: int
    frames: int
    a: int
    b: int
    left: int
    right: int
    anchor: int
    partial: int
    swaps: int
    degrees: int
    marks: Marks

    def key(self, stage: int, mode: str) -> tuple[int, ...]:
        """Match as in the previous search, using only within-corpus exposure."""
        uses = sorted((self.a.bit_length(), self.b.bit_length()))
        extra = ()
        if mode == "strict":
            extra = (self.partial, self.swaps, self.degrees)
        elif mode == "partial":
            extra = (self.partial,)
        return (
            *uses,
            self.left.bit_length(),
            self.right.bit_length(),
            self.frames if stage > 1 else 0,
            *extra,
        )

    @property
    def literal(self) -> int:
        """Count signed neighbors in common."""
        return self.left + self.right


def blocks(name: str, labels: Labels) -> Iterator[tuple[int, list[Link]]]:
    """Retain the two runs and all candidates separately."""
    for guarded, records in groupby(rows(name), key=lambda r: int(r[0])):
        pool = []
        for _, x, y, t, k, a, b, left, r, f, p, s, d in records:
            m = labels.marks(x, y)
            pool.append(
                Link(
                    x,
                    y,
                    int(t),
                    int(k),
                    int(a),
                    int(b),
                    int(left),
                    int(r),
                    int(f),
                    int(p),
                    int(s),
                    int(d),
                    m,
                )
            )
        yield guarded, pool


def places(
    pool: list[Link], count: int, column: str
) -> Iterator[tuple[Link, int, int]]:
    """Fill the quota, sharing credit over ties for last place."""
    items = sorted(pool, key=attrgetter(column), reverse=True)
    for _, group in groupby(items, key=attrgetter(column)):
        ties = list(group)
        taken = min(count, len(ties))
        for link in ties:
            yield link, len(ties), taken
        count -= taken
        if not count:
            return
    raise ValueError("Impossible quota")


def cohorts(
    pool: list[Link], stage: int, mode: str
) -> Iterator[tuple[list[Link], int]]:
    """Keep only bands in which a draw could change a decision."""
    cells: defaultdict[tuple[int, ...], list[Link]] = defaultdict(list)
    for p in pool:
        if p.step and p.step < stage:
            continue
        if mode in {"partial", "strict"} and not p.partial:
            continue
        cells[p.key(stage, mode)].append(p)
    for members in cells.values():
        n = sum(min(p.step, 3) == stage for p in members)
        if 0 < n < len(members):
            yield members, n


def compare(pool: list[Link], stage: int, mode: str) -> dict[str, tuple[Tally, Tally]]:
    """Return weighted totals and the contribution from recursive choices kept."""
    rows: dict[str, tuple[Tally, Tally]] = {
        k: (Tally(), Tally())
        for k in ("original", "draw", "literal", "anchor")
        if stage > 1 or k != "anchor"
    }
    for cell, n in cohorts(pool, stage, mode):
        for item in cell:
            rows["draw"][0].add(item.marks, len(cell), n)
            if min(item.step, 3) == stage:
                rows["draw"][1].add(item.marks, len(cell), n)
                for tally in rows["original"]:
                    tally.add(item.marks)
        for column in ("literal", "anchor"):
            if column in rows:
                for item, d, k in places(cell, n, column):
                    rows[column][0].add(item.marks, d, k)
                    if min(item.step, 3) == stage:
                        rows[column][1].add(item.marks, d, k)
    n_expected = rows["original"][0].value(0)
    if any(abs(t.value(0) - n_expected) > 1e-8 for t, _ in rows.values()):
        raise ValueError("Lost a place in a tie")
    return rows


def run(labels: Labels) -> None:
    """Give raw directed evidence and matched contrasts for the acquired pairs."""
    Tally.header(
        "corpus", "guard", "pass", "mode", "rule", "retained", "retained_synonyms"
    )
    for name in CORPORA:
        for guard, pool in blocks(name, labels):
            all_links: defaultdict[int, Tally] = defaultdict(Tally)
            counts: dict[str, int] = {}
            for p in pool:
                counts[p.x] = p.a
                counts[p.y] = p.b
                all_links[p.step].add(p.marks)
            for step in sorted(all_links):
                all_links[step].report(name, guard, step, "raw", "observed", "-", "-")
            excluded = set(sorted(counts, key=lambda x: (-counts[x], x))[:20])
            reduced = [p for p in pool if p.x not in excluded and p.y not in excluded]
            for stage in (1, 2, 3):
                for mode in ("all", "partial", "strict", "lower"):
                    if stage != 2 and mode != "all":
                        continue
                    sample = reduced if mode == "lower" else pool
                    for method, (tally, kept) in compare(sample, stage, mode).items():
                        tally.report(
                            name,
                            guard,
                            stage,
                            mode,
                            method,
                            show(kept.value(0)),
                            show(kept.value(2)),
                        )
