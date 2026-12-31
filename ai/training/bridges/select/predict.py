"""Decide which frozen exchanges to trust, without consulting any readings."""

from __future__ import annotations

from array import array
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT, TATOEBA, frames
from ai.training.bridges.propose import letters
from ai.training.bridges.rewrite import sample
from ai.training.bridges.sets import EDGES, ORDERS, cover, read
from ai.training.bridges.tables import PG
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence
    from pathlib import Path

    from ai.training.bridges.frames import Frame
    from ai.training.bridges.sets import Link, Words

FOLDER = OUT / "select"
PREDICTIONS = FOLDER / "predictions.tsv"
type Rivals = dict[str, Counter[str]]


class Positions(NamedTuple):
    """Count each distinct joint opportunity once for each pair of occupants."""

    available: Counter[str]
    shared: Rivals
    narrow: Rivals


def count_frames(groups: list[Words], rows: Iterable[Frame]) -> Positions:
    """Remove the entire display for each word, including all other occupants."""
    skip = {w: (g.cut, g.row) for g in groups for w in g.words}
    if len(skip) != 4 * len(groups):
        raise ValueError("Overlapping groups")
    omitted: Counter[str] = Counter()
    counts = Positions(
        Counter(), {w: Counter() for w in skip}, {w: Counter() for w in skip}
    )
    for cut, row, forms in rows:
        for x in forms:
            if x not in skip:
                continue
            if skip[x] == (cut, row):
                omitted[x] += 1
                continue
            counts.available[x] += 1
            counts.shared[x].update(y for y in forms if y != x)
            if len(forms) == 2:
                counts.narrow[x].update(y for y in forms if y != x)
    if omitted != Counter(dict.fromkeys(skip, 1)):
        raise ValueError("Lost a display")
    return counts


def contest(rows: Rivals, x: str, y: str) -> tuple[int, int]:
    """Return the pair count and the strongest challenger at either end."""
    if rows[x][y] != rows[y][x]:
        raise ValueError("Different displays excluded for members of one group")
    closest = max(
        (n for a, b in ((x, y), (y, x)) for z, n in rows[a].items() if z != b),
        default=0,
    )
    return rows[x][y], closest


type Columns = tuple[Counter[int], Counter[int]]


def neighbors(
    path: Path, starts: Sequence[int], omit: dict[int, int]
) -> dict[int, Columns]:
    """Read only the B prefix and withhold a different complete book per group."""
    result: dict[int, Columns] = {x: (Counter(), Counter()) for x in omit}
    if starts[0] != 2 or 0 in omit:
        raise ValueError("Expected the first complete book and nonboundary words")
    with path.open("rb") as stream:
        stream.seek(starts[0] * array("I").itemsize)
        for book, (start, stop) in enumerate(pairwise(starts)):
            text = array("I", [0])
            text.fromfile(stream, stop - start)
            if text[-1]:
                raise ValueError("A book ended in mid-paragraph")
            for p, x in enumerate(text):
                if x in omit and omit[x] != book:
                    left, right = result[x]
                    left[text[p - 1]] += 1
                    right[text[p + 1]] += 1
    return result


def overlap(
    left: Columns, right: Columns, blocked: set[int], *, reverse: bool = False
) -> Fraction:
    """Sum shared signed proportions, excluding the quartet as neighbors."""
    a, b = left[0].total(), right[0].total()
    if not a or not b:
        return Fraction()
    same = 0
    for d, row in enumerate(left):
        other = right[1 - d if reverse else d]
        same += sum(
            min(row[z] * b, other[z] * a) for z in (row.keys() & other.keys()) - blocked
        )
    return Fraction(same, 2 * a * b)


def competition(scores: dict[Link, Fraction], pair: Link) -> tuple[Fraction, Fraction]:
    """Compare with exactly the four other edges touching this pair."""
    challengers = [
        v for e, v in scores.items() if pair != e and not set(pair).isdisjoint(e)
    ]
    return scores[pair], max(challengers)


def word_ids(words: set[str]) -> dict[str, int]:
    """Stop as soon as the target words have received their original B IDs."""
    ids = {}
    with (PG / "index" / "words").open(encoding="utf-8") as lines:
        for i, line in enumerate(lines):
            w = line.rstrip("\n")
            if w in words:
                ids[w] = i
                if len(ids) == len(words):
                    return ids
    raise ValueError("Missing B word")


class Prediction(NamedTuple):
    """Integer witnesses and exact comparisons for one selected exchange."""

    group: int
    i: int
    j: int
    donor: int
    first: int
    book: int
    shared: int
    rival: int
    available: int
    narrow: int
    other: int
    share: Fraction
    frequency: Fraction
    rarity: Fraction
    spelling: Fraction
    signed: Fraction
    challenger: Fraction
    reflected: Fraction
    opposite: Fraction

    def gates(self) -> dict[str, bool]:
        """Apply the registered decisions equally to all uses of the pair."""
        wide = self.shared > self.rival
        thin = self.narrow > self.other
        primary = wide and thin
        b = self.signed > self.challenger
        r = self.reflected > self.opposite
        return {
            "panel": True,
            "A": primary,
            "A+B": primary and b,
            "wide": wide,
            "thin": thin,
            "majority": primary and 2 * self.shared > self.available,
            "B": b,
            "reflected": r,
            "A+reflected": primary and r,
        }

    def displayed(self) -> bool:
        """Check whether this exchange contains the sampled donor."""
        return self.donor in {self.i, self.j}

    def controls(self) -> dict[str, Fraction]:
        """Rank higher values first for all equal-budget comparisons."""
        return {
            "narrow": Fraction(self.narrow),
            "shared": Fraction(self.shared),
            "share": self.share,
            "frequency": self.frequency,
            "rarity": self.rarity,
            "spelling": self.spelling,
            "signed": self.signed,
            "reflected": self.reflected,
        }


class Comparison(NamedTuple):
    """Record which B evidence has been excluded, and both controls."""

    donor: int
    first: int
    book: int
    signed: dict[Link, Fraction]
    reflected: dict[Link, Fraction]


def compare_books(groups: list[Words]) -> Iterator[Comparison]:
    """Hold out each sampled donor's entire book for all its proposed exchanges."""
    starts = [int(v) for v in (OUT / "b.starts").read_text(encoding="utf-8").split()]
    displays = {s.cell.group: s.cell for s in sample()}
    ids = word_ids({w for g in groups for w in g.words})
    omitted = {k: bisect_right(starts, d.first) - 1 for k, d in displays.items()}
    if any(not 0 <= book < len(starts) - 1 for book in omitted.values()):
        raise ValueError("Display outside B")
    exclude = {ids[w]: book for k, book in omitted.items() for w in groups[k].words}
    profiles = neighbors(PG / "index" / "text", starts, exclude)
    for k, group in enumerate(groups):
        show = displays.get(k)
        codes = [ids[w] for w in group.words]
        signed = dict.fromkeys(EDGES, Fraction())
        reverse = signed.copy()
        if show and all(profiles[x][0] for x in codes):
            for i, j in EDGES:
                p, q = profiles[codes[i]], profiles[codes[j]]
                signed[(i, j)] = overlap(p, q, set(codes))
                reverse[(i, j)] = overlap(p, q, set(codes), reverse=True)
        yield Comparison(
            show.donor if show else -1,
            show.first if show else -1,
            omitted.get(k, -1),
            signed,
            reverse,
        )


def predict() -> Iterator[Prediction]:
    """Use the panel and sampled donor IDs solely to define opportunities."""
    groups = read()
    counts = count_frames(groups, frames())
    freq = Index(TATOEBA / "index")
    for k, b in enumerate(compare_books(groups)):
        group = groups[k]
        for i, j in ORDERS[group.winner]:
            x, y = group.words[i], group.words[j]
            u, v = freq.frequency(freq.ids[x]), freq.frequency(freq.ids[y])
            narrow, other = contest(counts.narrow, x, y)
            yield Prediction(
                k,
                i,
                j,
                b.donor,
                b.first,
                b.book,
                *contest(counts.shared, x, y),
                max(counts.available[x], counts.available[y]),
                narrow,
                other,
                cover(narrow, u + v),
                Fraction(min(u, v), max(u, v)),
                Fraction(-u - v),
                Fraction(2 * letters(x, y), len(x) + len(y)),
                *competition(b.signed, (i, j)),
                *competition(b.reflected, (i, j)),
            )


def save(path: Path, rows: list[Prediction]) -> None:
    """Record all decisions, including abstentions, before scoring anything."""
    with path.open("w", encoding="utf-8") as f:
        print(*Prediction._fields, *rows[0].gates(), sep="\t", file=f)
        for row in rows:
            print(*row, *map(int, row.gates().values()), sep="\t", file=f)


def load(path: Path = PREDICTIONS) -> list[Prediction]:
    """Fail if any rule no longer gives the frozen decisions."""
    result = []
    n = Prediction._fields.index("share")
    m = len(Prediction._fields)
    with path.open(encoding="utf-8") as f:
        header = next(f).split()
        for line in f:
            fields = line.split()
            row = Prediction._make([*map(int, fields[:n]), *map(Fraction, fields[n:m])])
            if header != [*Prediction._fields, *row.gates()] or list(
                map(int, fields[m:])
            ) != list(map(int, row.gates().values())):
                raise ValueError("Predictions changed")
            result.append(row)
    return result


def main() -> None:
    """Freeze and count the decisions before reading any judgments."""
    rows = list(predict())
    FOLDER.mkdir(exist_ok=True)
    save(PREDICTIONS, rows)
    if load() != rows:
        raise ValueError("Invalid frozen decisions")
    for mode in rows[0].gates():
        chosen = [r for r in rows if r.gates()[mode]]
        print(mode, len(chosen), sum(r.displayed() for r in chosen))


if __name__ == "__main__":
    main()
