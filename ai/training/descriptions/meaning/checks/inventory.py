"""Blind readings sampled from all final elections, regardless of available contrasts."""

from __future__ import annotations

import argparse
from collections import Counter
from math import ceil
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.checks import ratings, sample, witness
from ai.training.descriptions.meaning.checks.comparisons import (
    ROOT,
    Edge,
    edges,
    order,
    strict,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping, Sequence

    from ai.training.descriptions.meaning.checks.comparisons import Pair

LIMIT = {"first": 64, "later": 64, "third": 32, "shared_first": 32, "shared_later": 32}
type Draw = dict[str, list[Edge]]


def pools(proposals: Iterable[Edge]) -> Draw:
    """Retain every eligible pair, including common and repeated words."""
    result: Draw = {k: [] for k in LIMIT}
    for e in proposals:
        if not e.step or min(len(t.replace(" ", "")) for t in e.key) < 4:
            continue
        label = "first" if e.step == 1 else "later"
        if not strict(*e.key):
            label = "shared_" + label
        elif e.step == 3:
            result["third"].append(e)
        result[label].append(e)
    return result


def draw(eligible: Draw) -> Draw:
    """Take each pass's prespecified number in an independent fixed order."""
    return {
        k: sorted(rows, key=lambda e, source=k: order("pool", source, *e.key))[
            : LIMIT[k]
        ]
        for k, rows in eligible.items()
    }


def tag(e: Edge) -> str:
    """Make item IDs independent of how often a pair was sampled."""
    return order("inventory", *e.key).hex()[:12]


def unique(selected: Draw) -> dict[str, Edge]:
    """Deduplicate pass 3 observations before asking any reader."""
    items = {e for rows in selected.values() for e in rows}
    result = {tag(e): e for e in sorted(items)}
    if len(result) != len(items):
        raise ValueError("Repeated anonymous ID")
    return result


def packs(items: Sequence[Edge]) -> Iterator[tuple[str, list[str]]]:
    """Space out repeated words across readers without excluding any pairs."""
    frequency = Counter(w for e in items for w in e.tokens)
    congestion = {e: max(frequency[w] for w in e.tokens) for e in items}
    size = max(ceil(len(items) / sample.SIZE), max(frequency.values(), default=0))
    for stream in sample.ROLES:
        ordered = sorted(
            items,
            key=lambda e, s=stream: (
                -congestion[e],
                order("queue", s, tag(e)),
            ),
        )
        packets: list[list[str]] = [[] for _ in range(size)]
        used: list[set[str]] = [set() for _ in packets]
        for e in ordered:
            codes = e.tokens
            item = tag(e)
            choices = [
                i
                for i, batch in enumerate(packets)
                if len(batch) < sample.SIZE and used[i].isdisjoint(codes)
            ]
            if not choices:
                choices = [len(packets)]
                packets.append([])
                used.append(set())
            which = min(
                choices,
                key=lambda i, q=item, s=stream: (
                    len(packets[i]),
                    order("seat", q, s, str(i)),
                ),
            )
            packets[which].append(item)
            used[which].update(codes)
        for i, batch in enumerate(packets):
            if batch:
                yield (
                    f"{stream}{i:03d}",
                    sorted(batch, key=lambda k, s=stream: order("deal", s, k)),
                )


def generate(root: Path) -> None:
    """Fix the inventory draw without inspecting dictionary or other replies."""
    sample.verify(root)
    eligible = pools(edges(root / "proposals.tsv"))
    selected = draw(eligible)
    pairs = unique(selected)
    folder = root / "inventory"
    dest = folder / "packets"
    dest.mkdir(parents=True, exist_ok=True)
    sample.table(
        folder / "pool.tsv",
        "pool candidates drawn",
        ((k, str(len(eligible[k])), str(len(selected[k]))) for k in LIMIT),
    )
    sample.table(
        folder / "draws.tsv",
        "pool tag",
        ((k, tag(e)) for k, v in selected.items() for e in v),
    )
    sample.table(folder / "key.tsv", "tag x y", ((k, *e.key) for k, e in pairs.items()))
    files = [
        root / "sample.sha256",
        folder / "pool.tsv",
        folder / "draws.tsv",
        folder / "key.tsv",
    ]
    for name, batch in packs(list(pairs.values())):
        path = dest / (name + ".txt")
        path.write_text(
            "".join(f"{q}\t{pairs[q].x}\t{pairs[q].y}\n" for q in batch),
            encoding="utf-8",
        )
        files.append(path)
    with (folder / "sample.sha256").open("w", encoding="utf-8") as f:
        for path in files:
            print(sample.digest(path), path, sep="  ", file=f)
    print(len(pairs), "distinct pairs in", len(files) - 4, "packets")


def coverage(
    selected: Draw, labels: ratings.Ratings, marked: Mapping[Pair, witness.Marks]
) -> Iterator[tuple[str, ...]]:
    """Keep dictionary membership and lexical evidence distinct."""
    for pool, items in selected.items():
        counts: Counter[tuple[int, ...]] = Counter()
        for e in items:
            a = marked[e.key]
            b = ratings.both(*(labels[(s, tag(e))] for s in sample.ROLES))
            multi = int(" " in e.x + e.y)
            counts[(multi, a.headed, a.witness, b.close, b.same, b.unsure)] += 1
        for key, n in sorted(counts.items()):
            yield pool, *map(str, key), str(n)


def score(root: Path, answers: Path) -> None:
    """Report every pool on its own, even where two pools overlap."""
    folder = root / "inventory"
    sample.verify(root)
    sample.verify(folder)
    eligible = pools(edges(root / "proposals.tsv"))
    marked = witness.read_marks(root)
    selected = draw(eligible)
    pairs = unique(selected)
    orders = dict(packs(list(pairs.values())))
    if orders != ratings.displays(folder):
        raise ValueError("Readers received different samples")
    labels = ratings.by_packet(orders, answers)
    if set(labels) != {(s, k) for s in sample.ROLES for k in pairs}:
        raise ValueError("Incomplete responses")
    totals = []
    agreement = []
    for pool in LIMIT:
        for part in ("all", "single", "multi"):

            def use(e: Edge, kind: str = part) -> bool:
                multi = " " in e.x + e.y
                return kind == "all" or (kind == "multi") == multi

            all_pairs = list(filter(use, eligible[pool]))
            considered = list(filter(use, selected[pool]))
            cards = Counter(
                (labels[("a", tag(e))], labels[("b", tag(e))]) for e in considered
            )
            agreement.extend((pool, part, *k, str(v)) for k, v in sorted(cards.items()))
            fields = [
                sum(n * ratings.both(*k)[i] for k, n in cards.items())
                for i in range(len(ratings.Judgment._fields))
            ]
            sizes = (
                len(all_pairs),
                sum(marked[e.key].witness for e in all_pairs),
                len(considered),
                sum(marked[e.key].witness for e in considered),
            )
            totals.append((pool, part, *map(str, (*sizes, *fields))))
    sample.table(
        folder / "scores.tsv",
        "pool part eligible marked drawn witness " + " ".join(ratings.Judgment._fields),
        totals,
    )
    sample.table(folder / "agreements.tsv", "pool part a b count", agreement)
    sample.table(
        folder / "coverage.tsv",
        "pool multi heads witness close same unsure count",
        coverage(selected, labels, marked),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--prepare", action="store_true")
    action.add_argument("--merge", action="store_true")
    action.add_argument("--ratings", type=Path)
    args = parser.parse_args()
    if args.prepare:
        generate(args.root)
    elif args.merge:
        ratings.merge(args.root / "inventory", args.root / "inventory/ratings.tsv")
    else:
        score(args.root, args.ratings)
