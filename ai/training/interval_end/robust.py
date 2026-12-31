"""Separate construction, distance and book effects in the reserved panels."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.collect import WORK, books
from ai.training.interval_end.ledger import cases
from ai.training.interval_end.observations import Pairs
from ai.training.interval_end.overlap import screened
from ai.training.interval_end.population import document, selection
from ai.training.interval_end.score import Delta
from ai.training.interval_end.traces import decode

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = dict[str, str]


def read(panel: str, name: str) -> list[Row]:
    """Read a result table from the local analysis directory."""
    with (WORK / panel / (name + ".tsv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def describe(panel: str) -> None:
    """Show denominators after each stage of corpus screening."""
    kept = set(screened(panel))
    all_books = set(selection(panel))
    data = books()
    for group in (all_books, kept):
        print(
            "Books, paragraphs, tokens",
            len(group),
            sum(n for _, b, n, _, _ in data if b in group),
            sum(t for _, b, _, t, _ in data if b in group),
        )


def labels(r: Row) -> Iterator[str]:
    """Distinguish new adjacent pairs from new prefixes and distances from U."""
    yield "all"
    if int(r["new"]):
        yield "novel"
    if int(r["d"]) > 2:
        yield "far"
    if int(r["d"]) > 3:
        yield "beyond"
    if not int(r["seen_prefix"]):
        yield "unseen_prefix"
    elif not int(r["seen_all"]):
        yield "prefix_only"
    else:
        yield "attested"
    if r["z"] != r["second"]:
        yield "different_second"


def slices(changes: list[Row]) -> dict[str, list[Row]]:
    """Keep one example of each fully identified origin, gap and endpoint."""
    totals = {name: n for _, name, n, _, _ in books()}
    result: dict[str, list[Row]] = defaultdict(list)
    seen: set[tuple[str, str, str]] = set()
    for item in changes:
        for label in labels(item):
            result[label].append(item)
        n = totals[item["book"]]
        if n <= 10 * int(item["row"]) < 9 * n:
            result["middle"].append(item)
            if int(item["new"]):
                result["middle_novel"].append(item)
        key = item["u"], item["gap"], item["z"]
        if key not in seen and min(decode(item["gap"])) > 0:
            result["distinct"].append(item)
            if int(item["new"]):
                result["distinct_novel"].append(item)
            seen.add(key)
    return result


def effects(rows: list[Row], col: str) -> Counter[str]:
    """Keep the zeroes on groups where neither continuation wins."""
    scores: Counter[str] = Counter()
    for r in rows:
        scores[r[col]] += int(r["z"] == r["answer"]) - int(r["local"] == r["answer"])
    return scores


def spread(rows: list[Row], label: str, table: Index) -> None:
    """Bound concentration in the best single book, origin and closing spelling."""
    base = sum(r["answer"] == r["local"] for r in rows)
    hits = sum(r["answer"] == r["z"] for r in rows)
    print(label, "N, wins, losses, net", len(rows), hits, base, hits - base)
    for col in ("book", "u", "z"):
        values = effects(rows, col)
        key, best = values.most_common(1)[0]
        title = key if col == "book" else " ".join(table.words[t] for t in decode(key))
        print(
            " ",
            col,
            len(values),
            sum(n > 0 for n in values.values()),
            sum(n < 0 for n in values.values()),
            title,
            best,
            "without",
            hits - base - best,
        )
    top = {t for t, _ in effects(rows, "z").most_common(3)}
    keep = [r for r in rows if r["z"] not in top]
    print(
        "  excluding top 3",
        ",".join(sorted(table.words[int(t)] for t in top)),
        len(keep),
        sum(effects(keep, "z").values()),
    )


def compare(panel: str) -> None:
    """Compare paired scores against several competitors over all books."""
    rows = read(panel, "books")
    net = {(r["method"], r["book"]): int(r["gained"]) - int(r["lost"]) for r in rows}
    for other in (
        "firm_letters",
        "firm_open",
        "firm_initial",
        "firm_exposure",
        "firm_include",
        "firm_shuffle",
        "firm_near",
        "firm_ignore",
    ):
        delta = [net[("firm", b)] - net[(other, b)] for b in screened(panel)]
        print(
            "Firm minus",
            other,
            sum(delta),
            sum(d > 0 for d in delta),
            sum(d < 0 for d in delta),
            sum(delta) - max(delta),
        )


def contrasts(panel: str) -> None:
    """Check selection, control reuse and distance without using answers for matching."""
    grouped: dict[str, list[Row]] = defaultdict(list)
    for row in read(panel, "matches"):
        for label in labels_match(row):
            grouped[label].append(row)
    for label, rows in grouped.items():
        print(
            "same gap",
            label,
            len(rows),
            sum(int(r["hit"]) for r in rows),
            sum(int(r["alt_hit"]) for r in rows),
        )


def labels_match(row: Row) -> Iterator[str]:
    """Report first uses of controls and distinct gaps separately."""
    yield "all"
    if int(row["new"]):
        yield "new"
    if int(row["d"]) > 2:
        yield "far"
    if int(row["d"]) > 3:
        yield "beyond"
        if int(row["fresh"]):
            yield "beyond/fresh"
    if int(row["fresh"]):
        yield "fresh"
    if int(row["unique"]):
        yield "unique"


def direct(panel: str) -> None:
    """Pay the cost of proposing a new adjacency even for the simple +2 control."""
    tab = Index(HERE)
    pairs = Pairs()
    all_second = Delta()
    compete = Delta()
    for b in screened(panel):
        for c in cases(document(tab, b), WORK / panel / (b + ".bin")):
            x = c.given[-1]
            _, local, two, winner = c.direct
            if (
                x > 0
                and two > 0
                and tab.words[two].isalpha()
                and not pairs.contains(x, two)
            ):
                all_second.add(correct=c.answer == two, base=c.answer == local)
                if winner == two:
                    compete.add(correct=c.answer == two, base=c.answer == local)
    print("New +2 proposals", all_second, "after competition", compete)


def check(panel: str) -> None:
    """Require exact equality between the first-step and multi-step ledgers."""
    table = Index(HERE)
    describe(panel)
    changes = read(panel, "changes")
    for name, rows in slices(changes).items():
        spread(rows, name, table)
    ordinary = next(
        r
        for r in read(panel, "levels")
        if r["group"] == "all" and r["method"] == "firm"
    )
    generated = next(r for r in read(panel, "runs") if r["subset"] == "changed")
    if (
        int(ordinary["changed"]) != len(changes)
        or int(generated["n"]) != len(changes)
        or (ordinary["gained"], ordinary["lost"])
        != (generated["firm1"], generated["local1"])
    ):
        raise ValueError("Ledger mismatch")
    compare(panel)
    contrasts(panel)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("panel", choices=("dev", "primary", "repeat"))
    p.add_argument("--direct", action="store_true")
    args = p.parse_args()
    if args.direct:
        direct(args.panel)
    else:
        check(args.panel)
