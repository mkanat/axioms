"""Apply fixed boundary labels to choices saved before the comparison."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from io import StringIO
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.realign.paths import WORK, paths
from ai.training.initials.realign.witnesses.labels import ROOT, questions, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.realign.witnesses.labels import Name


type Comparison = tuple[str, str]
type Choices = dict[str, str]
type Panel = tuple[str, str]
type Location = tuple[int, int]


class Result(NamedTuple):
    """Retain page and folded name pair for clustered comparisons."""

    page: str
    pair: Name
    width: int
    options: Choices


def comparisons(channel: str) -> Iterator[Comparison]:
    """Keep checks on withheld witness pages separate from full training."""
    if channel.startswith("part23_"):
        for control in ("near", "far", "caps", "keep01", "both01"):
            yield "01", control
        for control in ("01", "near", "caps", "both01"):
            yield "otherS01", control
        return
    for control in ("near", "far", "caps", "keep", "both"):
        yield "single", control
    yield "cross", "single"
    yield "later", "cross"
    yield "forward", "fresh"
    if channel == "reverse":
        yield "otherS", "single"
        yield "otherS", "near"


def positions(split: str) -> dict[Location, Choices]:
    """Check each mask against the enumerated options at every ambiguous start."""
    methods = {
        method
        for channel in ("part23_reverse", "reverse")
        for pair in comparisons(channel)
        for method in pair
    }
    cases = {(q.row, q.column): q for q in questions(split)}
    proposals: dict[Location, Choices] = {}
    with (WORK / f"{split}.positions").open(encoding="utf-8") as raw:
        table = csv.DictReader(raw, delimiter="\t", quoting=csv.QUOTE_NONE)
        for row in table:
            key = int(row["row"]), int(row["column"])
            if key not in cases:
                continue
            q = cases[key]
            if key in proposals:
                raise ValueError("Repeated proposal")
            options = paths(tuple(q.names[-1].split()), q.short)
            proposals[key] = {method: row[method] for method in methods}
            if not set(proposals[key].values()).issubset(options):
                raise ValueError(f"Ineligible mask at {key}")
    if proposals.keys() != cases.keys():
        raise ValueError("Missing proposal at an ambiguous start")
    return proposals


def panels(split: str) -> dict[Panel, list[Result]]:
    """Join prepared evidence and choices, retaining all eligible controls."""
    proposed = positions(split)
    selected: dict[Panel, list[Result]] = defaultdict(list)
    with (ROOT / f"{split}.labels.tsv").open(encoding="utf-8") as raw:
        for r in csv.DictReader(raw, delimiter="\t", quoting=csv.QUOTE_NONE):
            where = int(r["row"]), int(r["column"])
            item = Result(
                r["page"],
                (r["short"], r["name"].casefold()),
                int(r["width"]),
                proposed[where],
            )
            selected[(r["source"], r["channel"])].append(item)
            if r["source"] == "train" and r["channel"] == "reverse":
                for name, keep in (
                    ("first", r["first_pair"] == "1"),
                    ("clean", r["overlap"] == "0"),
                    ("multiple", int(r["support_pages"]) >= 2),
                    ("unseen", r["seen"] == "0"),
                    ("all_unseen", r["any_seen"] == "0"),
                ):
                    if keep:
                        selected[("train", name)].append(item)
    return selected


HEADER = (
    "source",
    "check",
    "a",
    "b",
    "n",
    "a_right",
    "b_right",
    "change_mask",
    "change_start",
    "a_only",
    "b_only",
    "pages",
    "page_a",
    "page_b",
    "pairs",
    "pair_a",
    "pair_b",
)


def paired(items: list[Result], a: str, b: str) -> tuple[int, ...]:
    """Count correct starts, reversals and signs of balances within each group."""
    counts: Counter[str] = Counter()
    pages: Counter[str] = Counter()
    pairs: Counter[Name] = Counter()
    for item in items:
        x, y = item.options[a], item.options[b]
        win, loss = len(x) == item.width, len(y) == item.width
        counts["a_right"] += win
        counts["b_right"] += loss
        counts["change_mask"] += x != y
        counts["change_start"] += len(x) != len(y)
        counts["a_only"] += win and not loss
        counts["b_only"] += loss and not win
        pages[item.page] += win - loss
        pairs[item.pair] += win - loss
    return (
        len(items),
        *(counts[key] for key in HEADER[5:11]),
        len(pages),
        sum(x > 0 for x in pages.values()),
        sum(x < 0 for x in pages.values()),
        len(pairs),
        sum(x > 0 for x in pairs.values()),
        sum(x < 0 for x in pairs.values()),
    )


def score(split: str) -> None:
    """Report the full comparison table, including any empty subsets."""
    selected = panels(split)
    checks = (
        "reverse",
        "first",
        "clean",
        "multiple",
        "unseen",
        "all_unseen",
        "start",
        "agree",
        "article",
        "body",
        "fold_reverse",
        "fold_start",
        "part23_reverse",
        "part23_start",
    )
    sources: dict[str, tuple[str, ...]] = {"train": checks}
    if split == "test":
        sources["dev"] = ("reverse", "start", "agree")
    output = StringIO()
    output.write("\t".join(HEADER) + "\n")
    for source, checks_for_source in sources.items():
        for channel in checks_for_source:
            for a, b in comparisons(channel):
                counts = paired(selected[(source, channel)], a, b)
                output.write(
                    "\t".join((source, channel, a, b, *map(str, counts))) + "\n"
                )
    save(ROOT / f"{split}.scores.tsv", output.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    score(parser.parse_args().split)
