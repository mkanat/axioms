"""Reproduce large-sample comparisons and examine the actual promoted pairs."""

from __future__ import annotations

from collections import defaultdict
from csv import DictReader
from typing import TYPE_CHECKING

from ai.training.voynich.construct.similarity import dictionary

from .exam import TRANSITIONS
from .run import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .exam import Labels


def records(sample: str, table: str) -> Iterator[dict[str, str]]:
    """Filter the saved counts without reading any training text."""
    prefix = "books-" if sample == "books" else ""
    with (OUT / f"{prefix}{table}.tsv").open(encoding="utf8") as source:
        for row in DictReader(source, delimiter="\t"):
            if row["sample"] == sample:
                yield row


def summarize(sample: str) -> None:
    """Pool counts before computing scores with half credit for ties."""
    tables: dict[tuple[str, ...], list[int]] = defaultdict(lambda: [0] * 9)
    for row in records(sample, "scores"):
        key = tuple(row[k] for k in ("stage", "test", "before", "after"))
        for i, name in enumerate(TRANSITIONS.split()):
            tables[key][i] += int(row[name])
    print("stage test before after n before% after% changed net")
    for key, counts in tables.items():
        total = sum(counts)
        if total:
            before = sum((i // 3) * n for i, n in enumerate(counts)) / 2
            after = sum((i % 3) * n for i, n in enumerate(counts)) / 2
            changed = total - counts[0] - counts[4] - counts[8]
            print(
                *key,
                total,
                f"{100 * before / total:.3f}",
                f"{100 * after / total:.3f}",
                changed,
                after - before,
            )


def check_links(sample: str, exams: dict[str, Labels]) -> None:
    """Check distinct spellings, defining gains and losses within each panel."""
    sources: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    for row in records(sample, "links"):
        sources[row["source"]].add((row["panel"], row["x"], row["y"]))
    sources["added"] = sources["B"] - sources["B_literal"]
    sources["dropped"] = sources["B_literal"] - sources["B"]
    print("source panel_pairs distinct nouns common first")
    for name, links in sources.items():
        pairs = {(x, y) for _, x, y in links}
        nouns = {
            (x, y) for x, y in pairs if x in exams["close"] and y in exams["close"]
        }
        shared = [
            sum(bool(exams[k][x] & exams[k][y]) for x, y in nouns)
            for k in ("close", "first")
        ]
        print(name, len(links), len(pairs), len(nouns), *shared)


def main() -> None:
    """Read both large studies, using the same dictionary only for grading."""
    exams = dictionary()
    for sample in ("large", "books"):
        print(sample)
        summarize(sample)
        check_links(sample, exams)


if __name__ == "__main__":
    main()
