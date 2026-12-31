"""Check the ancestry of all retained exchanges, including the other half of training."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align import compare, exchange, ledger, prepare

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Correspondence = tuple[int, int]
type Tape = tuple[int, ...]
DISTANCES = (-3, -2, -1, 1, 2, 3)


class Witness(NamedTuple):
    """Two fillers and their positions on an independently chosen paragraph pair."""

    x: int
    y: int
    j: int
    a: int
    b: int
    d: int


def witnesses(path: Path) -> Iterator[Witness]:
    """Keep both origin spellings for later checks."""
    with path.open(encoding="ascii") as f:
        for line in f:
            yield Witness(*map(int, line.split()))


class Paragraphs:
    """Compact offsets and a single view of the visible position stream."""

    def __init__(self, path: Path) -> None:
        """Keep the positions of ignored numerals and punctuation."""
        self.values = compare.little(path)
        self.offsets: list[int] = []
        i = 0
        while i < len(self.values):
            self.offsets.append(i)
            i += self.values[i] + 1
        if i != len(self.values):
            raise ValueError("Incomplete paragraph")

    def __getitem__(self, i: int) -> Tape:
        """Read one opening with the exclusions used when learning correspondences."""
        j = self.offsets[i]
        return tuple(
            x % prepare.MASS if not x & prepare.DIGIT else 0
            for x in self.values[j + 1 : j + self.values[j] + 1]
        )


def unique(words: Tape) -> dict[int, int]:
    """Use repeated spellings only to exclude the corresponding positions."""
    where: dict[int, int] = {}
    for i, w in enumerate(words):
        if w:
            where[w] = -1 if w in where else i
    return where


@dataclass(slots=True)
class Source:
    """The first two distinct literal origins suffice to determine eligibility."""

    n: int = 0
    anchors: set[int] = field(default_factory=set)

    def add(self, origins: set[int]) -> None:
        """Count each paragraph pair once."""
        self.n += 1
        if len(self.anchors) < 2:
            self.anchors.update(origins)


type Options = defaultdict[Correspondence, Source]


def initial(
    rows: tuple[Tape, Tape], wanted: tuple[set[int], set[int]], options: Options
) -> None:
    """Check a complete set of competitors for each used second-round origin."""
    left, right = rows
    a, b = unique(left), unique(right)
    found: defaultdict[Correspondence, set[int]] = defaultdict(set)
    for w in a.keys() & b.keys():
        i, j = a[w], b[w]
        if i < 0 or j < 0:
            continue
        for d in DISTANCES:
            if not (0 <= i + d < len(left) and 0 <= j + d < len(right)):
                continue
            x, y = left[i + d], right[j + d]
            if not x or not y or x in b or y in a:
                continue
            if x not in wanted[0] and y not in wanted[1]:
                continue
            if a[x] >= 0 and b[y] >= 0:
                found[(x, y)].add(w)
    for link, origins in found.items():
        options[link].add(origins)


def accepted(options: Options) -> set[Correspondence]:
    """Require unique mutual best partners among eligible two-row links."""
    left: defaultdict[int, list[tuple[int, int]]] = defaultdict(list)
    right: defaultdict[int, list[tuple[int, int]]] = defaultdict(list)
    for (x, y), item in options.items():
        if item.n >= 2 and len(item.anchors) >= 2:
            left[x].append((item.n, y))
            right[y].append((item.n, x))

    def wins(rows: list[tuple[int, int]]) -> int:
        n = max(k for k, _ in rows)
        eligible = [x for k, x in rows if k == n]
        return eligible[0] if len(eligible) == 1 else 0

    chosen = {y: wins(order) for y, order in right.items()}
    return {
        (x, y)
        for x, candidates in left.items()
        if (y := wins(candidates)) and chosen[y] == x
    }


class History:
    """Training pairs recovered jointly from the two directions of search."""

    def __init__(self, folder: Path) -> None:
        """Obtain the actual winners used, ignoring any name comparison at this step."""
        self.en = Paragraphs(folder / "public" / "en")
        self.simple = Paragraphs(folder / "public" / "simple")
        self.book = ledger.Book(folder, "visible")
        self.picked: dict[int, int] = {}
        for j in range(len(self.simple.offsets)):
            proposal = ledger.request(self.book.votes["simple"], j, 0)
            if proposal.ties == 1 and proposal.rank >> 24 >= 2:
                back = ledger.request(self.book.votes["en"], proposal.row, 0)
                if back.ties == 1 and back.row == j:
                    self.picked[j] = proposal.row

    def rows(self, j: int) -> tuple[Tape, Tape]:
        """Retrieve the two paragraph positions of one strict link."""
        return self.en[self.picked[j]], self.simple[j]

    def verify(self, used: set[tuple[int, int, int]]) -> None:
        """Re-establish the strongest partners in the opposite half only."""
        for fold in (0, 1):
            required = {(x, y) for x, y, k in used if k == fold}
            wanted = {x for x, _ in required}, {y for _, y in required}
            options: Options = defaultdict(Source)
            for j in self.picked:
                if j % 2 != fold:
                    initial(self.rows(j), wanted, options)
            if not required <= accepted(options):
                raise ValueError("Second-round witness lacks independent origin")


def check(rows: tuple[Tape, Tape], entry: Witness) -> None:
    """Confirm both locations and the exclusive occupancy requirements."""
    a, b = map(unique, rows)
    x, y, _, u, v, d = entry
    if d not in DISTANCES or x in b or y in a:
        raise ValueError("Invalid pair or offset")
    if min(a[x], b[y], a[u], b[v]) < 0 or a[x] - a[u] != d or b[y] - b[v] != d:
        raise ValueError("Displacement or uniqueness disagreement")
    if u != v and (u in b or v in a):
        raise ValueError("Second-round origin occurs on the opposite side")


def describe(
    folder: Path, stage: str, study: History, words: list[str]
) -> Iterator[list[object]]:
    """Check counts and summarize what each accepted exchange required."""
    with (folder / stage).open(encoding="ascii") as f:
        expected = {
            (x, y): (n, k)
            for line in f
            for x, y, n, k in [tuple(map(int, line.split()))]
        }
    grouped: defaultdict[Correspondence, list[Witness]] = defaultdict(list)
    for witness in witnesses(folder / f"{stage}.support"):
        check(study.rows(witness.j), witness)
        grouped[(witness.x, witness.y)].append(witness)
    if expected.keys() != grouped.keys():
        raise ValueError("Missing exchange evidence")
    for (x, y), items in sorted(
        grouped.items(), key=lambda item: (words[item[0][0]], words[item[0][1]])
    ):
        rows = {t.j for t in items}
        literals = {t.j for t in items if t.a == t.b}
        via = {t.j for t in items if t.a != t.b}
        anchors = {t.a for t in items}
        if (
            (len(rows), len(anchors)) != expected[(x, y)]
            or len(rows) < 3
            or len(anchors) < 2
        ):
            raise ValueError("Wrong exchange counts")
        verified = {
            j
            for j in rows
            if study.book.names["simple"][j] == study.book.names["en"][study.picked[j]]
        }
        true_anchors = {t.a for t in items if t.j in verified}
        yield [
            stage,
            words[x],
            words[y],
            len(rows),
            len(anchors),
            len(verified),
            len(true_anchors),
            len(literals),
            len(via),
            len(via - literals),
            sum(j % 2 for j in rows),
        ]


def run(work: Path = prepare.WORK) -> None:
    """Replay the opposite folds before using the article key to count successes."""
    folder = work / "lexicon"
    study = History(work / "train")
    used = {
        (t.a, t.b, t.j % 2) for t in witnesses(folder / "twice.support") if t.a != t.b
    }
    study.verify(used)
    words = exchange.words(work / "train")
    with (folder / "lineage.tsv").open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "round",
                "ordinary",
                "simple",
                "rows",
                "anchors",
                "correct",
                "correct_anchors",
                "literal_rows",
                "derived_rows",
                "only_derived",
                "odd_rows",
            ]
        )
        for stage in ("direct", "twice"):
            w.writerows(describe(folder, stage, study, words))


if __name__ == "__main__":
    run()
