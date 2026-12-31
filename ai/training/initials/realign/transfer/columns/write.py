"""Write the two original baselines using only the opposite half of the articles."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.inventory import LITERAL
from ai.training.initials.realign.inverse import prefix
from ai.training.initials.realign.transfer.columns.prepare import HERE, SOURCES, marks
from ai.training.initials.realign.writing import Gate
from ai.training.initials.write import Choice, Lookup, Reading, load

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words

KINDS = {"R": "revised", "1": "one", "2": "two", "3": "three"}
HEADER = "row\tcolumn\tsource\tz\tpair\tvote_z\tvote_pair\tseen\n"


class Response(NamedTuple):
    """Keep Literal and Prefer, plus the support for the last visible word."""

    z: str
    pair: str
    vote_z: str
    vote_pair: str
    seen: int


class Columns:
    """Indices for just the queries ending in an eligible short spelling."""

    def __init__(self, names: set[str]) -> None:
        """Allocate only the lookups used by these two writers."""
        self.lookup = Lookup({}, names, {})
        self.seen: dict[str, int] = {}
        for tag in (*LITERAL, "revised"):
            for mode in ("z", "pair"):
                self.lookup.tables[(tag, mode)] = {}
        for tag in ("one", "revised"):
            self.lookup.tables[(tag, "mask")] = {}
        self.lookup.tables[("revised", "rules")] = {}

    def add(self, label: str, first: Choice, pair: Choice) -> None:
        """Apply the observation threshold to the column, preserving tied winners."""
        tag = KINDS[label[0]]
        key = label[1:]
        if tag == "one":
            self.seen[key] = first.total
        if tag != "revised" and first.total < 2:
            return
        self.lookup.tables[(tag, "z")][key] = first
        self.lookup.tables[(tag, "pair")][key] = pair

    def masks(self, source: str) -> None:
        """Set the original mask counts and all-occurrence share denominators."""
        tables = self.lookup.tables
        for label, winner in load(HERE / (source + ".masks"), None).items():
            tag = KINDS[label[0]]
            key = label[1:]
            tables[(tag, "mask")][key] = winner
            count = (
                self.seen[key] if tag == "one" else tables[("revised", "z")][key].total
            )
            if not 0 < winner.support <= winner.total <= count:
                raise ValueError("Invalid mask support")
            if tag == "revised":
                tables[("revised", "rules")][key] = Choice(
                    count, winner.support, winner.text
                )

    def answer(self, left: Words) -> Response:
        """Use the observed signs, then enforce both checks for casting a vote."""
        if not left or not prefix(left[-1]):
            raise ValueError("Not an eligible prompt")
        r = Reading(left, self.lookup)
        z = Gate.from_reading(r, "z")
        pair = Gate.from_reading(r, "pair")
        projection = r.mask("revised")
        first = (
            projection.text
            if z.allowed and projection.beats(z.baseline)
            else z.baseline.text
        )
        both = (
            projection.text + " )"
            if pair.allowed and projection.beats(pair.baseline)
            else pair.baseline.text
        )
        return Response(
            z.baseline.text, pair.baseline.text, first, both, self.seen.get(left[-1], 0)
        )


def counts(name: str) -> Iterator[tuple[int, str, Choice, Choice]]:
    """Read the bounded memory reducer's full winning counts."""
    with (HERE / name).open(encoding="utf-8") as f:
        for line in f:
            i, key, n, u, a, v, b = line.removesuffix("\n").split("\t")
            yield int(i), key, Choice(int(n), int(u), a), Choice(int(n), int(v), b)


def read() -> dict[str, Columns]:
    """Build independent tables, then verify each source's observation totals."""
    sources = {name: Columns(marks(name)) for name in SOURCES}
    totals: Counter[tuple[str, str]] = Counter()
    for i, key, z, pair in counts("counts.tsv"):
        name = SOURCES[i]
        totals[(name, key[0])] += z.total
        sources[name].add(key, z, pair)
    for s, c in sources.items():
        c.masks(s)
        n = sum(c.seen.values())
        if any(totals[(s, i)] != n for i in "123"):
            raise ValueError("Inconsistent suffix support")
        print(
            "source",
            s,
            "openings",
            totals[(s, "R")],
            "eligible",
            n,
            "short spellings",
            len(c.seen),
        )
    return sources


def run() -> None:
    """Read no continuation at any query location."""
    sources = read()
    seen: Counter[str] = Counter()
    target = HERE / "outputs.pending"
    with (
        (HERE / "prompts.tsv").open(encoding="utf-8") as prompts,
        target.open("w", encoding="utf-8") as out,
    ):
        out.write(HEADER)
        for line in prompts:
            row, col, source, left = line.split("\t")
            result = sources[source].answer(tuple(left.split()))
            out.write("\t".join((row, col, source, *map(str, result))) + "\n")
            seen[source] += 1
    for s, other in zip(SOURCES, reversed(SOURCES), strict=True):
        if seen[s] != sum(sources[other].seen.values()):
            raise ValueError("Query count differs from opposite source")
    target.replace(HERE / "outputs.tsv")
    print("queries", seen.total(), *sorted(seen.items()))


if __name__ == "__main__":
    run()
