"""Check book, lexical and distance concentration after the blind comparisons."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.collect import books
from ai.training.interval_end.open.scan import DEST, PANELS, RIVALS, keep
from ai.training.interval_end.traces import decode

if TYPE_CHECKING:
    from collections.abc import Iterator


type Table = dict[tuple[str, str], dict[str, str]]


def rows(panel: str, source: str) -> Iterator[dict[str, str]]:
    """Read the small numerical tables and stream all changed proposals."""
    with (DEST / panel / (source + ".tsv")).open(encoding="utf-8") as f:
        yield from csv.DictReader(f, delimiter="\t")


def book_effects(table: Table, names: list[str]) -> None:
    """Keep each origin's gains and costs paired in each complete book."""
    for a, b in (
        ("joint", "local"),
        ("joint", "join_now"),
        ("joint", "pending"),
        ("guard", "joint"),
        ("combined", "joint"),
    ):
        for depth in ("one", "two", "three", "six"):
            diff = [
                int(table[(book, a)][depth]) - int(table[(book, b)][depth])
                for book in names
            ]
            total = int(table[("word", a)][depth]) - int(table[("word", b)][depth])
            if sum(diff) != total:
                raise ValueError("Book totals disagree")
            print(
                a,
                b,
                depth,
                total,
                sum(n > 0 for n in diff),
                sum(n < 0 for n in diff),
                max(diff),
                total - max(diff),
            )


def effects(panel: str, first: Table) -> None:
    """Identify the most influential opening and closing Masses for each writer."""
    table = Index(HERE)
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    prior: dict[tuple[int, bool], Counter[str]] = defaultdict(Counter)
    n: Counter[str] = Counter()
    for row in rows(panel, "events"):
        if row["kind"] != "word":
            continue
        rule = row["rule"]
        changed = int(row["written"] == row["actual"]) - int(
            row["local"] == row["actual"]
        )
        u = decode(row["span"])[: int(row["width"])]
        opening = " ".join(table.words[t] for t in u)
        z = table.words[int(row["z"])]
        n[rule] += 1
        counts[(rule, "opening")][opening] += changed
        counts[(rule, "closing")][z] += changed
        if row["new"] == "1":
            counts[(rule, "new")][z] += changed
        if int(row["age"]) > 0:
            counts[(rule, "later")][z] += changed
            if rule == "joint":
                key = int(row["age"]), int(row["exact_width"]) >= 4
                prior[key]["n"] += 1
                for method in ("local", "written", "longer"):
                    prior[key][method] += int(row[method] == row["actual"])
    for name in RIVALS:
        if n[name] != int(first[("word", name)]["changed"]) or sum(
            counts[(name, "closing")].values()
        ) != int(first[("word", name)]["net"]):
            raise ValueError("Unaccounted proposal")
    for source, terms in sorted(counts.items()):
        top = terms.most_common(3)
        print(
            *source,
            len(terms),
            sum(terms.values()),
            top,
            sum(terms.values()) - sum(n for _, n in top),
        )
    for (age, longer), matches in sorted(prior.items()):
        print("Earlier", age, "longer", longer, dict(matches))


def divergence(panel: str) -> None:
    """Locate the first changed decision on each successful longer path."""
    gains: dict[int, Counter[int]] = defaultdict(Counter)
    for item in rows(panel, "paths"):
        if item["rule"] == "joint" and item["middle"] == item["gain"] == "1":
            gains[int(item["depth"])][int(item["first"]) - int(item["p"]) + 1] += 1
    for k, counts in sorted(gains.items()):
        print("First difference through", k, sorted(counts.items()))


def check(panel: str) -> None:
    """Check that first-step and full-census tabulations cover every position."""
    names = keep(panel)
    chosen = set(names)
    print(
        len(names),
        "books,",
        sum(n for _, name, _, n, _ in books() if name in chosen),
        "tokens",
    )
    first = {(r["group"], r["rule"]): r for r in rows(panel, "first")}
    complete = {(r["group"], r["rule"]): r for r in rows(panel, "complete")}
    for key, entry in complete.items():
        if key in first and first[key]["hits"] != entry["one"]:
            raise ValueError("Single versus multi-position totals disagree")
    for label in ("all", "word", "mark", "unknown"):
        for name in RIVALS:
            total = first[(label, name)]
            if int(total["hits"]) != int(first[(label, "local")]["hits"]) + int(
                total["net"]
            ):
                raise ValueError("Incorrect paired result")
    book_effects(complete, names)
    effects(panel, first)
    divergence(panel)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("panel", choices=("dev", *PANELS))
    check(cli.parse_args().panel)
