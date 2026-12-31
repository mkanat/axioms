"""Check complete exchanged displays against other articles' destination titles."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from itertools import product
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.report import numbers, rows
from ai.training.prose.combined.checks.run import Trial

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.combined.checks.report import Row

type Labels = dict[int, int]
type Stratum = tuple[str, int, int, bool, int, int]
LEVEL = ("any_title", "separate_articles", "both_replicated")


@dataclass(slots=True, frozen=True)
class Exchange:
    """Two distinct full spellings at an exchange, identified by their display IDs."""

    cut: int
    page: int
    donor: int
    source: str
    x: int
    y: int
    eligible: bool
    exact: bool
    clear: bool

    @classmethod
    def read(cls, r: Row) -> Exchange:
        """Store compact fields for both orders of partner selection."""
        return cls(
            int(r["cut"]),
            int(r["page"]),
            int(r["donor_page"]),
            r["source"],
            int(r["x"]),
            int(r["y"]),
            bool(int(r["eligible"])),
            bool(int(r["exact"])),
            bool(int(r["clear"])),
        )


def strength(a: Labels, b: Labels) -> int:
    """Test any title, opposite article parities, then two parities on both sides."""
    if len(a) > len(b):
        return strength(b, a)
    answer = 0
    for k, mask in a.items():
        if other := b.get(k, 0):
            if mask == other == 3:
                return 3
            answer = max(answer, 2 if (mask | other) == 3 else 1)
    return answer


class Displays:
    """Load complete displays and exclude all of the training donor articles."""

    def __init__(self, t: Trial) -> None:
        """Check the number of labels and the full set of requested spellings."""
        data = numbers(t.work / "title.requests")
        count, skip = data[:2]
        if len(data) != 2 + 5 * count + skip:
            raise ValueError("Malformed request file")
        self.words: list[tuple[int, ...]] = [(0,)]
        self.destinations: list[Labels] = [{}]
        for i in range(2, 2 + 5 * count, 5):
            self.words.append(tuple(x for x in data[i : i + 5] if x))
            self.destinations.append({})
        self.exclude = set(data[2 + 5 * count :])
        observed = numbers(t.work / "title.matches").cast("B").cast("Q")
        zero, n, matched, stored = observed[-4:]
        expected = 38590 if t.pilot else 122608289
        if zero or n != expected or not n >= matched >= stored == len(observed) - 4:
            raise ValueError("Incomplete scan of training article links")
        for record in observed[:-4]:
            index = record >> 32
            mask = 1 << (record & 1)
            key = (record & 0xFFFFFFFF) >> 1
            if not (key and 1 <= index <= count):
                raise ValueError("Invalid display or title key")
            dest = self.destinations[index]
            dest[key] = dest.get(key, 0) | mask
        pairs = sum(map(len, self.destinations))
        self.summary = f"{n} retained training links, {matched} qualifying links, {pairs} display-title pairs"

    def common(self, x: int, y: int) -> bool:
        """Ask whether the two complete displays share any Mass."""
        return any(word in self.words[y] for word in self.words[x])

    def level(self, x: int, y: int) -> int:
        """Determine the strongest supported identity question."""
        return strength(self.destinations[x], self.destinations[y])

    def stratum(self, p: Exchange) -> Stratum:
        """Match exact word widths and the sizes of both observed sets in bands."""
        x, y = p.x, p.y
        return (
            p.source,
            len(self.words[x]),
            len(self.words[y]),
            self.common(x, y),
            len(self.destinations[x]).bit_length(),
            len(self.destinations[y]).bit_length(),
        )

    def swap(self, a: Exchange, b: Exchange, *, shared: bool) -> bool:
        """Prevent self comparisons, repeated articles and changes of overlap class."""
        return (
            a.page != b.page
            and a.donor != b.donor
            and len({a.x, a.y, b.x, b.y}) == 4
            and self.common(a.x, b.y) == shared
            and self.common(b.x, a.y) == shared
        )

    def pairs(
        self, items: list[Exchange], *, shared: bool
    ) -> Iterator[tuple[Exchange, Exchange]]:
        """Match the first unused item with the next admissible one, preserving order."""
        pending = deque(items)
        counts = Counter(r.y for r in items)
        while len(pending) > 1 and len(counts) > 1:
            a = pending.popleft()
            counts[a.y] -= 1
            if not counts[a.y]:
                del counts[a.y]
            b = next(
                (
                    partner
                    for partner in pending
                    if self.swap(a, partner, shared=shared)
                ),
                None,
            )
            if b is None:
                continue
            pending.remove(b)
            counts[b.y] -= 1
            if not counts[b.y]:
                del counts[b.y]
            yield a, b

    def validate(self, t: Trial) -> list[Exchange]:
        """Require the same source page, donor site, exchange width and success."""
        pages = numbers(t.home / "prose" / "train" / "pages")
        starts = numbers(t.home / "links" / "index" / "starts")
        result = []
        for pair, m in zip(
            rows(t.work / "title_pairs.tsv"), rows(t.work / "flanks.tsv"), strict=True
        ):
            if any(
                pair[k] != m[k]
                for k in (
                    "cut",
                    "row",
                    "page",
                    "donor",
                    "source",
                    "h",
                    "w",
                    "v",
                    "exact",
                    "clear",
                )
            ):
                raise ValueError("Exchange ledger mismatch")
            p = Exchange.read(pair)
            i = bisect_right(starts, int(m["donor"])) - 1
            if (
                p.donor != pages[i]
                or p.eligible != (int(m["available"]) >= 6)
                or len(self.words[p.x]) != int(m["w"])
                or len(self.words[p.y]) != int(m["v"])
                or p.x == p.y
            ):
                raise ValueError("Incorrect placement record")
            result.append(p)
        if self.exclude != {p.donor for p in result}:
            raise ValueError("Incorrect exclusion set")
        return result


def groups(item: Exchange, key: Stratum) -> Iterator[str]:
    """Separate cases by what was observed and by the outcomes of writing."""
    yield "all"
    yield item.source
    yield "shared_Mass" if key[3] else "disjoint"
    yield "equal_width" if key[1] == key[2] else "unequal_width"
    if key[4] == key[5] == 1:
        yield "single"
        if not key[3]:
            yield "single_disjoint"
    if item.clear:
        yield "clear"
    if item.eligible:
        yield "eligible"
        yield "exact" if item.exact else "miss"
    else:
        yield "short"


@dataclass(slots=True)
class Totals:
    """Report label coverage before conditional overlap rates."""

    n: int = 0
    hit: int = 0
    coverage: list[int] = field(default_factory=lambda: [0] * 4)
    agreement: list[int] = field(default_factory=lambda: [0] * 3)

    def add(self, p: Exchange, band: Stratum, level: int) -> None:
        """Distinguish no labels from an observed disagreement."""
        self.n += 1
        self.hit += p.exact
        self.coverage[int(bool(band[4])) + 2 * int(bool(band[5]))] += 1
        for i in range(level):
            self.agreement[i] += 1


@dataclass(slots=True)
class Pairing:
    """Compare agreement under the original and displaced assignments."""

    n: int = 0
    displaced: int = 0
    actual: int = 0
    gains: int = 0
    losses: int = 0
    both_correct: int = 0

    def add(self, a: int, b: int, i: int, *, hit: bool) -> None:
        """Score one side of a two-way exchange."""
        self.n += 1
        self.actual += a > i
        self.displaced += b > i
        self.gains += a > i >= b
        self.losses += b > i >= a
        self.both_correct += hit and a > i


def summarize(
    t: Trial, d: Displays, proposals: list[Exchange]
) -> dict[Stratum, list[Exchange]]:
    """Preserve first exposure to each ordered pair before any outcome restriction."""
    used: set[tuple[int, int]] = set()
    counts: defaultdict[tuple[str, str], Totals] = defaultdict(Totals)
    strata: defaultdict[Stratum, list[Exchange]] = defaultdict(list)
    for item in proposals:
        band = d.stratum(item)
        form = (item.x, item.y)
        new = form not in used
        used.add(form)
        if new and band[4] and band[5]:
            strata[band].append(item)
        value = d.level(*form)
        for label in groups(item, band):
            counts[("all", label)].add(item, band, value)
            if new:
                counts[("first", label)].add(item, band, value)
    with (t.work / "titles.tsv").open("w", encoding="ascii") as out:
        print(
            "set\tgroup\tn\thits\tneither\tx_only\ty_only\tboth\tany_title\tseparate_articles\tboth_replicated",
            file=out,
        )
        for (scope, label), a in sorted(counts.items()):
            print(
                scope, label, a.n, a.hit, *a.coverage, *a.agreement, sep="\t", file=out
            )
    return strata


def paired(t: Trial, d: Displays, strata: dict[Stratum, list[Exchange]]) -> None:
    """Evaluate paired controls both forward and backward in each group."""
    counts: defaultdict[tuple[str, str, str], Pairing] = defaultdict(Pairing)
    for key, items in strata.items():
        for order in ("forward", "reverse"):
            seq = items if order == "forward" else items[::-1]
            for p, q in d.pairs(seq, shared=key[3]):
                for i, j in ((p, q), (q, p)):
                    a = d.level(i.x, i.y)
                    b = d.level(i.x, j.y)
                    for label, (k, name) in product(groups(i, key), enumerate(LEVEL)):
                        counts[(order, label, name)].add(a, b, k, hit=i.exact)
    with (t.work / "titles_controls.tsv").open("w", encoding="ascii") as out:
        print(
            "order\tgroup\tevidence\tn\tdisplaced\tactual\tgains\tlosses\tactual_and_hit",
            file=out,
        )
        for keys, score in sorted(counts.items()):
            print(
                *keys,
                score.n,
                score.displaced,
                score.actual,
                score.gains,
                score.losses,
                score.both_correct,
                sep="\t",
                file=out,
            )


def report(t: Trial) -> None:
    """Invoke this stage after obtaining and verifying the original donor records."""
    d = Displays(t)
    proposals = d.validate(t)
    strata = summarize(t, d, proposals)
    paired(t, d, strata)
    print(d.summary)
    (t.work / "title_counts.log").write_text(d.summary + "\n", encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument(
        "--step", choices=("requests", "scan", "report"), action="append"
    )
    args = parser.parse_args()
    trial = Trial(args.split, args.pilot)
    for stage in args.step or ("requests", "scan", "report"):
        if stage == "report":
            report(trial)
        else:
            trial.program("title_" + stage)
