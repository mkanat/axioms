"""Compare raw and normalized evidence where both choose a different pairing."""

from __future__ import annotations

import subprocess
import tempfile
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import median
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import partner
from ai.training.bridges.frames import OUT, TATOEBA
from ai.training.bridges.independent import observed
from ai.training.bridges.propose import Profile, transfer
from ai.training.bridges.sets import (
    ORDERS,
    Words,
    choose,
    inventory,
    possible,
    read,
    separate,
)
from ai.training.bridges.tables import PG, SIGNS, Books, Cells, numbers
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.bridges.sets import Evidence, Four, Pair
    from ai.training.bridges.tables import Side


class Dispute(NamedTuple):
    """Keep both unique decisions on one common set."""

    group: Words
    raw: int


def classify(
    evidence: Evidence, cases: dict[Four, tuple[int, int]]
) -> tuple[Counter[str], list[Dispute]]:
    """Account for every eligible set before either priority or disjointness."""
    counts: Counter[str] = Counter()
    disagreements = []
    for words, (cut, row) in cases.items():
        raw = [
            min(evidence.narrow[(words[i], words[j])] for i, j in matching)
            for matching in ORDERS
        ]
        high = max(raw)
        if high == 0:
            counts["no_complete_pairing"] += 1
            continue
        winner, share = choose(words, evidence)
        if winner < 0:
            counts["both_tied" if raw.count(high) > 1 else "normalized_tied"] += 1
        elif raw.count(high) > 1:
            counts[
                "raw_tie_includes" if raw[winner] == high else "raw_tie_excludes"
            ] += 1
        elif raw[winner] == high:
            counts["same"] += 1
        else:
            counts["different"] += 1
            group = Words(words, cut, row, winner, share)
            disagreements.append(Dispute(group, raw.index(high)))
    disagreements.sort(key=lambda case: case.group.signature())
    return counts, disagreements


class Item(NamedTuple):
    """Identify both predictions for a single opportunity."""

    number: int
    donor: str
    raw: Pair
    normalized: Pair


def links(cases: Sequence[Dispute]) -> list[Item]:
    """Give each pairing two opportunities to find a separately linked exchange."""
    return [
        Item(i, "", x, y)
        for i, (g, raw) in enumerate(cases)
        for x, y in zip(g.pairs(raw), g.pairs(g.winner), strict=True)
    ]


def prepare(words: set[str], index: Index, label: str, folder: Path) -> Cells:
    """Count neighbors for all disputed words without modifying the original tables."""
    source = TATOEBA if label == "a" else PG
    centers = folder / f"{label}.centers"
    numbers(centers, sorted(index.ids[x] for x in words))
    subprocess.run(
        [
            OUT / "neighbors",
            source / "index" / "text",
            centers,
            OUT / f"{label}.starts",
            folder / f"{label}.cells",
        ],
        check=True,
    )
    return Cells(folder, label, index)


def profiles(cells: Cells, cases: Sequence[Dispute]) -> Iterator[Profile]:
    """Reuse the same position table whenever a word appears in another quartet."""
    sides: dict[tuple[str, int], Side] = {}
    for g, _ in cases:
        for w in g.words:
            for d in SIGNS:
                if (w, d) not in sides:
                    sides[(w, d)] = cells.side(w, d)
        yield Profile(
            [cells.totals[w] for w in g.words],
            {d: [sides[(w, d)] for w in g.words] for d in SIGNS},
        )


def positions(cases: Sequence[Dispute], a: Index, b: Index) -> dict[int, list[Item]]:
    """Use the original offer rule before checking any later adjacency."""
    words = {x for g, _ in cases for x in g.words}
    result: dict[int, list[Item]] = {d: [] for d in SIGNS}
    with tempfile.TemporaryDirectory() as tmp:
        first = profiles(prepare(words, a, "a", Path(tmp)), cases)
        second = profiles(prepare(words, b, "b", Path(tmp)), cases)
        for i, ((g, raw), left, right) in enumerate(
            zip(cases, first, second, strict=True)
        ):
            for f in transfer(i, g, left, right):
                x = g.words[partner(raw, f.donor)]
                y = g.words[partner(g.winner, f.donor)]
                r = (x, f.word) if f.sign == 1 else (f.word, x)
                n = (y, f.word) if f.sign == 1 else (f.word, y)
                result[f.sign].append(Item(i, g.words[f.donor], r, n))
    return result


def confirmations(
    items: Sequence[Item], a: Index, pg: Index, books: Books
) -> set[Pair]:
    """Reject any A or B repetition and require witnesses in two different C books."""
    pairs = {p for item in items for p in (item.raw, item.normalized)}
    result = set()
    starts = books.starts
    for pair in pairs:
        ends = pg.witnesses(pg.encode(pair), 2)
        if a.contains(a.encode(pair)) or (ends and min(ends) < starts[books.cut]):
            raise ValueError(f"Proposed adjacency already observed for {pair}")
        if len(ends) >= 2 and bisect_right(starts, min(ends)) < bisect_right(
            starts, max(ends)
        ):
            result.add(pair)
    return result


def tally(items: Sequence[Item], hits: set[Pair]) -> dict[str, int]:
    """Track repeated opportunities and count identical predictions separately."""
    margins: Counter[int] = Counter()
    raw = {t.raw for t in items}
    normalized = {t.normalized for t in items}
    for t in items:
        margins[t.number] += int(t.normalized in hits) - int(t.raw in hits)
    return {
        "sets": len(margins),
        "donors": len({(t.number, t.donor) for t in items if t.donor}),
        "attempts": len(items),
        "raw": sum(t.raw in hits for t in items),
        "normalized": sum(t.normalized in hits for t in items),
        "won": sum(x > 0 for x in margins.values()),
        "tied": sum(x == 0 for x in margins.values()),
        "lost": sum(x < 0 for x in margins.values()),
        "unique_raw": len(raw),
        "unique_normalized": len(normalized),
        "common": len(raw & normalized),
        "confirmed_raw": len(raw & hits),
        "confirmed_normalized": len(normalized & hits),
        "confirmed_common": len(raw & normalized & hits),
    }


def sample(cases: Sequence[Dispute], prefix: str = "") -> set[int]:
    """Apply a content digest before keeping disjoint quartets."""
    groups = [g for g, _ in cases]
    order = sorted(groups, key=lambda g: key(prefix + " ".join(g.words)))
    keep = set(separate(order))
    return {i for i, g in enumerate(groups) if g in keep}


def sensitivity(
    items: Sequence[Item], hits: set[Pair], samples: list[set[int]]
) -> dict[str, float]:
    """Measure dependence on disjoint selection, reusing the same observations."""
    counts = Counter(t.number for t in items)
    margins: Counter[int] = Counter()
    for t in items:
        margins[t.number] += int(t.normalized in hits) - int(t.raw in hits)
    differences = [
        100 * sum(margins[i] for i in s) / sum(counts[i] for i in s) for s in samples
    ]
    return {
        "won": sum(x > 0 for x in differences),
        "tied": sum(x == 0 for x in differences),
        "lost": sum(x < 0 for x in differences),
        "min_pp": round(min(differences), 2),
        "median_pp": round(median(differences), 2),
        "max_pp": round(max(differences), 2),
    }


def main() -> None:
    """Replay the exhaustive comparison and its disjoint subset."""
    evidence = inventory()
    counts, cases = classify(evidence, possible(evidence.eligible))
    print(counts.total(), dict(counts), flush=True)
    selected = sample(cases)
    subset = {cases[i].group for i in selected}
    draws = [sample(cases, f"{i}/") for i in range(100)]
    sizes = [len(s) for s in draws]
    print("alternate orders, sizes", min(sizes), median(sizes), max(sizes))
    main_words = {x for g in read() for x in g.words}
    for label, groups in (("disjoint", subset), ("all", {g for g, _ in cases})):
        words = {w for g in groups for w in g.words}
        print(
            label,
            len(groups),
            "sets",
            len(words),
            "words",
            len(words & main_words),
            "reused from main",
            flush=True,
        )
    a = Index(TATOEBA / "index")
    pg = Index(PG / "index")
    books = Books.find(pg)
    offers = positions(cases, a, pg)
    external = {pair for split in ("dev", "test") for _, pair in observed(split)}
    for label, items, hits in (
        ("linked", links(cases), external),
        ("followers", offers[1], confirmations(offers[1], a, pg, books)),
        ("predecessors", offers[-1], confirmations(offers[-1], a, pg, books)),
    ):
        single = [t for t in items if t.number in selected]
        print(label, "disjoint", tally(single, hits))
        print(label, "all", tally(items, hits))
        print(label, "alternate orders", sensitivity(items, hits, draws))


if __name__ == "__main__":
    main()
