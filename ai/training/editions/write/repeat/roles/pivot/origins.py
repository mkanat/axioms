"""Read one position after an earlier word, then realign on a longer interval."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.roles.matrix import observations
from ai.training.editions.write.repeat.roles.twins.columns import Table, visible
from ai.training.editions.write.reverse.local import START
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from ai.training.editions.write.repeat.cases import Question
    from ai.training.editions.write.repeat.roles.matrix import Matrix
    from ai.training.editions.write.run import Seq

OUTER = WIDE + 4
type Votes = Counter[int]
type Profile = dict[int, Votes]
type Choices = dict[str, int]


def winner(c: Votes) -> int:
    """Take a unique leader supported by at least two observations."""
    a, b = c[0], c[1]
    if max(a, b) < 2 or a == b:
        return -1
    return int(a < b)


@dataclass
class Rows:
    """Two ways of comparing positions, separately or in pairs."""

    counts: Profile = field(default_factory=lambda: {0: Counter(), 1: Counter()})

    def support(self) -> int:
        """Record coverage of the less frequently observed origin."""
        return min(row.total() for row in self.counts.values())

    def distinct(self, g: int) -> int:
        """Count ways to observe both groups in either order."""
        a, b = self.counts[0], self.counts[1]
        same = a[0] * b[1]
        crossed = a[1] * b[0]
        if same > crossed and min(a[0], b[1]) >= 2:
            return g
        if crossed > same and min(a[1], b[0]) >= 2:
            return 1 - g
        return -1


class Cut(NamedTuple):
    """Read an earlier pair of words, with its distance and alignment."""

    p: str
    e: str
    d: int
    g: int
    coverage: int


VARIANTS = (
    "scan",
    "distinct",
    "literal",
    "withheld",
    "reverse",
    "far",
    "exact",
    "bare",
    "opposite",
)
SEARCH = (*VARIANTS, "first", "inside")
MARKED = ("hint", "hint_distinct", "hint_literal", "hint_opposite")
METHODS = ("joined", "wider", *SEARCH, *MARKED)


@dataclass
class Intervals:
    """Use first the adjacent appearances of the repeated word, then positions farther away."""

    forms: dict[str, int]
    adjacent: dict[str, Votes] = field(default_factory=lambda: defaultdict(Counter))
    direct: dict[tuple[str, str], Votes] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    short: dict[str, Rows] = field(default_factory=lambda: defaultdict(Rows))
    long: dict[str, Rows] = field(default_factory=lambda: defaultdict(Rows))
    flipped: dict[str, Rows] = field(default_factory=lambda: defaultdict(Rows))
    fixed: dict[tuple[str, int], Rows] = field(
        default_factory=lambda: defaultdict(Rows)
    )
    plain: Rows = field(default_factory=Rows)

    def group(self, p: str) -> int:
        """Find the aligned group directly following this source word."""
        c = self.adjacent.get(p)
        return winner(c) if c else -1

    def enter(self, a: Seq, i: int, word: str) -> None:
        """Count a single earlier origin for each distance at this site."""
        t = self.forms[word]
        for d in range(3, min(i, OUTER) + 1):
            p, e = a[i - d : i - d + 2]
            if not (p.isalpha() and e.isalpha()):
                continue
            if d <= WIDE:
                self.direct[(p, e)][t] += 1
                if (r := self.group(e)) >= 0:
                    self.flipped[p].counts[r][t] += 1
            g = self.group(p)
            if g < 0:
                continue
            self.fixed[(e, d)].counts[g][t] += 1
            if d <= WIDE:
                self.short[e].counts[g][t] += 1
                self.plain.counts[g][t] += 1
            else:
                self.long[e].counts[g][t] += 1

    def cut(self, x: Seq, i: int, j: int) -> Cut:
        """Get two consecutive origin words, without reading a second request."""
        p, e = x[i : i + 2]
        strength = self.short[e].support() if e in self.short else 0
        return Cut(p, e, j - i, self.group(p), strength)

    def choices(self, c: Cut) -> Choices:
        """Read several predictions from exactly the same chosen words."""
        p, e, d, g, _ = c
        direct = self.direct.get((p, e), Counter())
        if g < 0:
            return {k: winner(direct) if k == "literal" else -1 for k in VARIANTS}
        candidates = self.short.get(e, Rows())
        counts = candidates.counts[g]
        return {
            "scan": winner(counts),
            "distinct": candidates.distinct(g),
            "literal": winner(direct),
            "withheld": winner(counts - direct),
            "reverse": winner(self.flipped.get(e, Rows()).counts[g]),
            "far": winner(self.long.get(e, Rows()).counts[g]),
            "exact": winner(self.fixed.get((e, d), Rows()).counts[g]),
            "bare": winner(self.plain.counts[g]),
            "opposite": 1 - g,
        }

    def infer(self, x: Seq, i: int, j: int, hint: int) -> tuple[Choices, Cut | None]:
        """Search between the two source occurrences and compare a marked position separately."""
        all_cuts = (self.cut(x, k, j) for k in range(i + 1, j - 2))
        eligible = [
            c
            for c in all_cuts
            if c.g >= 0 and c.coverage >= 2 and c.p.isalpha() and c.e.isalpha()
        ]
        closest = max(eligible, key=lambda c: (c.coverage, -c.d), default=None)
        earliest = max(eligible, key=lambda c: c.coverage, default=None)
        inside = max(
            (c for c in eligible if c.d <= WIDE),
            key=lambda c: (c.coverage, -c.d),
            default=None,
        )
        votes = self.choices(closest) if closest else dict.fromkeys(VARIANTS, -1)
        votes["first"] = self.choices(earliest)["scan"] if earliest else -1
        votes["inside"] = self.choices(inside)["scan"] if inside else -1
        if hint < 0:
            votes.update(dict.fromkeys(MARKED, -1))
        else:
            marked = self.choices(self.cut(x, hint, j))
            votes["hint"] = marked["scan"]
            for name in ("distinct", "literal", "opposite"):
                votes["hint_" + name] = marked[name]
        return votes, closest


def wider(a: Seq, b: Seq, i: int, j: int) -> dict[int, str]:
    """Extend only the previous positions by four, leaving the positive side intact."""
    result = visible(a, b, i, j)
    for d in range(WIDE + 1, OUTER + 1):
        if j - d == -1:
            result[-d] = START
        elif j >= d:
            result[-d] = b[j - d]
    return result


@dataclass
class Origins:
    """Align two pairs of forms before pursuing their earlier evidence."""

    table: Table
    intervals: dict[str, Intervals]

    @classmethod
    def train(cls, data: str, cuts: str, matrix: Matrix) -> Origins:
        """Restrict the comparison to words with exactly two mutually preferred pairs."""
        pairs = []
        for x, partners in matrix.partners.items():
            unique = [
                (x, y, z) for y in partners if (z := matrix.other(x, y)) and y < z
            ]
            if len(unique) == 2:
                pairs.extend(sorted(unique))
        table = Table({(x, w) for x, y, z in pairs for w in (y, z)})
        sites = []
        for line, raw in zip(data.splitlines(), cuts.splitlines(), strict=True):
            a, b = ((*s.split(), END) for s in line.split("\t"))
            for (i, j), (u, v) in pairwise(observations(raw)):
                if u - i > WIDE or v - j > WIDE:
                    continue
                if found := table.sites.get((a[i], b[j])):
                    found.enter(wider(a, b, i, j))
                    sites.append((a, i, b[j]))
        table.align(pairs)
        groups = {}
        for x, y, z in pairs:
            first, other = table.aligned[(x, y)], table.aligned[(x, z)]
            if x in groups or len(first) != 2:
                continue
            forms = {w: t for t, row in enumerate((first, other)) for w in row}
            groups[x] = Intervals(forms)
        kept = [(groups[a[i]], a, i, w) for a, i, w in sites if a[i] in groups]
        for group, a, i, w in kept:
            if i > 0:
                group.adjacent[a[i - 1]][group.forms[w]] += 1
        for group, a, i, w in kept:
            group.enter(a, i, w)
        return cls(table, groups)

    def predict(
        self, q: Question, y: Seq, pair: tuple[str, str], hint: int
    ) -> tuple[list[str], Cut | None]:
        """Use plain source positions for intervals, target positions for the previous controls."""
        x, i, j = q.x, q.i, q.j
        word = x[j]
        group = self.intervals[word]
        g, h = (group.forms[w] for w in pair)
        if g == h:
            raise ValueError("Partners fall into the same alignment")
        a = (*x, END)
        decisions = [
            self.table.decide("joined", word, pair, fn(a, y, j, len(y))).word
            for fn in (visible, wider)
        ]
        outcomes, c = group.infer(x, i, j, hint)
        decisions.extend(pair[int(outcomes[k] == h)] for k in (*SEARCH, *MARKED))
        return decisions, c
