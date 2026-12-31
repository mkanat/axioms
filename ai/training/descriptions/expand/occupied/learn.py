"""Learn which positions of a connector could already be present in a prompt."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand import inputs, seat

if TYPE_CHECKING:
    from ai.training.descriptions.expand.inputs import Ids, Words

ROOT = inputs.WORK / "occupied"
OBS = ROOT / "places.tsv"
METHODS = ("both", "same", "occupied")


def prepare() -> None:
    """Count distinct first words supporting each connector in each name width."""
    root = inputs.WORK
    width = Counter(len(q.seat.left) for q in seat.read(root / "closed")).most_common(
        1
    )[0][0]
    counts: Counter[tuple[int, Ids, int]] = Counter()
    heads: dict[tuple[int, Ids, int], set[int]] = defaultdict(set)
    first = {}
    for row in seat.read(root / "broad"):
        if len(row.seat.left) > width:
            continue
        key = (row.name, row.seat.left, row.seat.right)
        counts[key] += 1
        first.setdefault(key, row.page)
        heads[key].add(row.topic[0])
    needed = {w for _, c, r in counts for w in (*c, r)}
    with (inputs.index() / "words").open(encoding="utf-8") as names:
        terms = {i: word.rstrip("\n") for i, word in enumerate(names) if i in needed}
    ROOT.mkdir(exist_ok=True)
    with OBS.open("w", encoding="utf-8") as out:
        for key, n in counts.items():
            k, c, r = key
            print(
                k,
                " ".join(terms[q] for q in c),
                terms[r],
                first[key],
                n,
                len(heads[key]),
                sep="\t",
                file=out,
            )


class Evidence(NamedTuple):
    """Keep the number of training rows and the earliest location of each choice."""

    pages: int
    first: int


type Table = dict[Words, Evidence]


def read() -> dict[tuple[int, str], Table]:
    """Admit positions supported by at least three different first Masses."""
    data: dict[tuple[int, str], Table] = defaultdict(dict)
    with OBS.open(encoding="utf-8") as stream:
        for line in stream:
            width, left, right, source, total, distinct = line.rstrip("\n").split("\t")
            if int(distinct) >= 3:
                data[(int(width), right)][tuple(left.split())] = Evidence(
                    int(total), int(source)
                )
    return data


def related(a: Words, b: Words) -> bool:
    """Check whether exchanging one Mass can match two phrases."""
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b, strict=True)) == 1


class Occupants:
    """Exchange one occupied position at a time, then realign on any shared interval."""

    def __init__(self, table: Table) -> None:
        """Use only the supplied training observations."""
        self.table = table
        self.known: dict[Words, Table] = {}

    def family(self, c: Words) -> Table:
        """Close the set of permitted substitutions at one position at a time."""
        if c in self.known:
            return self.known[c]
        keep = {c}
        while more := {
            q for q in self.table if q not in keep and any(related(q, a) for a in keep)
        }:
            keep.update(more)
        self.known[c] = {q: item for q, item in self.table.items() if q in keep}
        return self.known[c]

    def propose(self, c: Words, d: Words) -> dict[str, Words]:
        """Return the remaining connector for each proposal and control."""
        if not c or not d:
            raise ValueError("Missing observations")
        literal = c
        best = (0, 0, 0, 0)
        full = partial = c
        same_width = (0, 0, 0, 0)
        family = self.family(c)
        for h in range(1, min(len(c) + 1, len(d))):
            overlap = d[:h]
            if overlap == c[-h:]:
                literal = c[:-h]
            for k in range(len(c) - h + 1):
                formed = c[:k] + overlap
                if formed not in self.table:
                    continue
                support = [e for s, e in family.items() if s[: len(formed)] == formed]
                if not support:
                    continue
                rank = (h, sum(e.pages for e in support), k, -self.table[formed].first)
                if len(formed) == len(c) and rank > same_width:
                    same_width = rank
                    partial = c[:k]
                if rank > best:
                    best = rank
                    full = c[:k]
        return {"both": c, "same": literal, "family": partial, "occupied": full}


if __name__ == "__main__":
    prepare()
