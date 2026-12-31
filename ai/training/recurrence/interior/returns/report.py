"""Test the selected transfer on the reference continuation and diagnostic subsets."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import binary
from ai.training.prose.literal.prior import EARLIER
from ai.training.recurrence.interior.report import Paired, through_end
from ai.training.recurrence.interior.returns.alignment import Proposal, Translations
from ai.training.recurrence.interior.returns.witnesses import HERE, choices
from ai.training.recurrence.interior.returns.write import RULES, ballots, covered
from ai.training.recurrence.ledger import DATA, clean
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.recurrence.interior.returns.witnesses import Choice
    from ai.training.recurrence.interior.returns.write import Ballot
    from ai.training.recurrence.ledger import Seq


def selected(p: Choice, b: Ballot) -> Proposal:
    """Recover the leading transfer and check its signed evidence."""
    q = p.q
    if b.details[:4] != (q.number, q.row, q.cut, p.site):
        raise ValueError("Changed site")
    t = Translations(p.x, p.y)
    i, u, j, v, h = b.details[4:9]
    x = p.x[i : i + u]
    y = p.y[j : j + v]
    r = Proposal(i, u, j, v, h, t.left(i, j), t.right(i + u, j + v), x == y)
    actual = r.changed(p)
    if len(x) != u or len(y) != v or y != p.words[h : h + v]:
        raise ValueError("Wrong recurrent interval")
    if b.details[9:11] != (r.left.same, r.right.same) or not r.support:
        raise ValueError("Different displacement")
    old = p.surface(p.words)
    if (
        old != b.output["tie"]
        or actual != b.output["open"]
        or (actual if covered(r) else old) != b.output["return"]
    ):
        raise ValueError("Different answer")
    return r


def pairs(split: str, source: Sites) -> Iterator[tuple[Choice, Ballot]]:
    """Match positions saved before scoring to the retained witness."""
    stream = ballots(split)
    b = next(stream, None)
    for p in choices(split, source):
        if b is not None and b.details[0] == p.q.number:
            yield p, b
            b = next(stream, None)
    if b is not None:
        raise ValueError("Unused decision")


def unique(x: Seq, s: Seq) -> bool:
    """Check for a single complete occurrence, even if occurrences can overlap."""
    return sum(x[i : i + len(s)] == s for i, t in enumerate(x) if t == s[0]) == 1


class Answer(NamedTuple):
    """An eligible opening and the now visible continuation."""

    p: Choice
    b: Ballot
    r: Proposal
    donor: Seq
    truth: Seq
    n: int
    clear: bool
    unseen: bool
    unseen_at_start: int

    @property
    def changed(self) -> bool:
        """Count surface changes after spelling any prior X markers."""
        return self.b.output["return"] != self.b.output["tie"]

    def diagnostics(self) -> Iterator[str]:
        """Describe the old vote, any farther signed ties, and width changes."""
        p, r = self.p, self.r
        q = p.q
        yield "sole" if q.sites == 1 else "tied" if p.tie else "plural"
        yield "moved" if p.step < 6 else "literal"
        yield "equal" if r.u == r.v else "resize"
        yield "ambiguous" if self.b.details[-1] else "determined"
        yield "one_word" if r.u == r.v == 1 else "collection"
        yield "whole" if r.h + r.u <= 6 else "partial"
        if r.support > r.run:
            yield "separated"
        if r.left.same and r.right.same:
            yield "both_sides"
        if r.old == 2:
            yield "two_old"
        yield "retained" if r.old else "new_origin"
        if q.cut - q.width - p.a - r.i - r.u >= 12:
            yield "far"
        if not r.h:
            yield "next"
        if q.literal < q.matched:
            yield "longer"
        if q.visible[-q.literal :] != self.donor[-q.literal :]:
            yield "different_suffix"

    def identity(self) -> Iterator[str]:
        """Check the actual two neighboring spellings and repeated Collections."""
        p, r = self.p, self.r
        x = p.q.visible
        y = self.donor
        i = p.q.width + p.a + r.i
        j = len(y) - len(p.y) - p.z + r.j
        a = x[i : i + r.u]
        b = y[j : j + r.v]
        if p.x[r.i : r.i + r.u] != a or b != p.y[r.j : r.j + r.v]:
            raise ValueError("Wrong interior copy")
        close = x[i - 1] == y[j - 1] and x[i + r.u] == y[j + r.v]
        yield "neighbors" if close else "mismatch"
        if unique(x, a) and unique(y, b):
            yield "once"
            if self.clear:
                yield "clear_once"
        if any(t >= self.unseen_at_start for t in a):
            yield "new_spelling"


def donor_prefix(s: Sites, p: Choice) -> Seq:
    """Expose a training opening only to test its actual immediate neighbors."""
    r, cut = s.raw[4 * p.site : 4 * p.site + 2]
    start = s.starts[r]
    return tuple(s.text[start : start + cut])


def answers(split: str) -> Iterator[Answer]:
    """Read reference words only in the scoring pass."""
    folder = EARLIER / "prose" / split
    clean_rows = clean(split)
    source = Sites()
    threshold = (DATA / "characters").stat().st_size
    seen = exposures(split)
    text = binary(folder / "text")
    starts = binary(folder / "starts")
    for p, b in pairs(split, source):
        q = p.q
        cut = starts[q.row] + q.cut
        if tuple(text[starts[q.row] : cut]) != q.visible:
            raise ValueError("Different opening")
        truth = through_end(tuple(text[cut : cut + 6]))
        n = len(truth) - int(0 in truth)
        yield Answer(
            p,
            b,
            selected(p, b),
            donor_prefix(source, p),
            truth,
            n,
            q.row in clean_rows,
            n == 6 and seen[truth].paragraph < 0,
            threshold,
        )


@dataclass
class Counts:
    """Horizon, article and replacement diagnostics on the same set of openings."""

    total: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    pages: set[int] = field(default_factory=set)
    here: int = 0
    old: int = 0
    new: int = 0
    ready: int = 0
    through: int = 0
    results: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))
    pairs: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))

    def add(self, t: Answer, *, all_rules: bool) -> None:
        """Measure a hit only on the exact sequence through the stated horizon."""
        self.total += 1
        self.two += t.n >= 2
        self.three += t.n >= 3
        self.six += t.n >= 6
        a = t.b.output
        row = t.p.q.row
        if t.n >= 6:
            self.pages.add(row)
            h, u = t.r.h, t.r.u
            if t.changed and a["tie"][:h] == t.truth[:h]:
                self.here += 1
                self.old += a["tie"][h] == t.truth[h]
                self.new += a["return"][h] == t.truth[h]
                if h + u <= 6:
                    self.ready += 1
                    self.through += a["return"][: h + u] == t.truth[: h + u]
        for k in RULES if all_rules else ("tie", "return"):
            self.results[k].add(row, t.n, t.truth, a[k], a["tie"])
            if all_rules and k not in {"tie", "return"}:
                self.pairs["return-" + k].add(row, t.n, t.truth, a["return"], a[k])
        if all_rules:
            for k in ("local", "mass"):
                self.pairs["closed-" + k].add(row, t.n, t.truth, a["closed"], a[k])

    def show(self, name: str) -> None:
        """Display alternative gains against both reference methods."""
        print(
            "panel", name, self.total, self.two, self.three, self.six, len(self.pages)
        )
        for k, v in self.results.items():
            print(k, *v.counts())
        for k, v in self.pairs.items():
            print("pair", k, *v.counts()[5:])
        print(
            "return-position", self.here, self.old, self.new, self.ready, self.through
        )


class Selection:
    """Select first modifications per page or per projected return position."""

    def __init__(self) -> None:
        """Keep the order of the writing requests."""
        self.rows: set[int] = set()
        self.positions: set[tuple[int, int]] = set()

    def groups(self, t: Answer) -> Iterator[str]:
        """Choose the first opening before consulting remaining length."""
        yield "all"
        if t.clear:
            yield "clear"
        if t.unseen:
            yield "unseen"
        if not t.changed:
            return
        yield "changed"
        q = t.p.q
        if q.row not in self.rows:
            self.rows.add(q.row)
            yield "first"
        key = q.row, q.cut + t.r.h
        if key not in self.positions:
            self.positions.add(key)
            yield "first_position"
        if t.clear:
            yield "clear_changed"
            if t.unseen:
                yield "clear_unseen"
        if t.unseen:
            yield "unseen_changed"
        yield from t.diagnostics()
        yield from t.identity()


def note(f: TextIO, t: Answer, names: list[str]) -> None:
    """Store only the coordinates of exact gains and losses for checking."""
    a = t.b.output
    if t.n == 6 and t.changed and t.truth in {a["tie"], a["return"]}:
        p = t.p
        q = p.q
        print(
            "+" if a["return"] == t.truth else "-",
            q.row,
            q.cut,
            t.r.h,
            p.site,
            ",".join(names),
            file=f,
        )


def report(split: str) -> None:
    """Preserve denominators even when an earlier transfer was wrong."""
    counts: dict[str, Counts] = defaultdict(Counts)
    panels = Selection()
    full = {"all", "clear", "unseen", "changed", "first", "first_position"}
    with (HERE / f"{split}.changes").open("w", encoding="utf-8") as f:
        for t in answers(split):
            names = list(panels.groups(t))
            note(f, t, names)
            for name in names:
                counts[name].add(t, all_rules=name in full)
    print("panel name n n2 n3 n6 pages6")
    print(
        "rule first two three six full changes6 win6 loss6 positive6 negative6 changes1 win1 loss1 positive1 negative1"
    )
    print(
        "pair trial-control changes6 win6 loss6 positive6 negative6 changes1 win1 loss1 positive1 negative1"
    )
    print("return-position reached6 old1 new1 complete6 through6")
    for k, v in counts.items():
        v.show(k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    report(parser.parse_args().split)
