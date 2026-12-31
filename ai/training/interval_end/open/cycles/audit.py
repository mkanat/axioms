"""Verify the changed-versus-unresolved accounting and compare approaches within each book."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.open.cycles.ledger import METHODS
from ai.training.interval_end.open.cycles.proof import ACTIONS
from ai.training.interval_end.open.cycles.survey import DEST, PANELS, keep
from ai.training.interval_end.traces import decode

if TYPE_CHECKING:
    from collections.abc import Iterator


type Summary = dict[tuple[str, str], Counter[str]]
type Shapes = dict[tuple[str, str], Counter[str]]


def rows(panel: str, label: str) -> Iterator[dict[str, str]]:
    """Stream a generated table by header."""
    with (DEST / panel / (label + ".tsv")).open(encoding="utf-8") as source:
        yield from csv.DictReader(source, delimiter="\t")


def read_summary(panel: str) -> Summary:
    """Check the four mutually exclusive possible outcomes."""
    stats: Summary = {}
    for row in rows(panel, "summary"):
        key = (row.pop("group"), row.pop("rule"))
        total = Counter({k: int(v) for k, v in row.items()})
        if total["n"] != sum(total[t] for t in ("cycle", "end", "abstain", "open")):
            raise ValueError("Unclassified decisions")
        stats[key] = total
    return stats


def populations(panel: str, stats: Summary) -> None:
    """Check membership in overlapping selections."""
    for r in rows(panel, "support"):
        tag = r["group"]
        if int(r["n"]) != stats[(tag, "joint")]["cycle"]:
            raise ValueError("Support totals disagree")
    for label in ("loop", "visible"):
        for rule in METHODS:
            if (
                stats[(label, rule)]
                != stats[(label + "/words", rule)] + stats[(label + "/marks", rule)]
            ):
                raise ValueError("Lost words or marks")


def verify(panel: str) -> Summary:
    """Check paired counts, cycle types and the book-by-book sums."""
    stats = read_summary(panel)
    populations(panel, stats)
    shapes: Shapes = defaultdict(Counter)
    for record in rows(panel, "periods"):
        shapes[(record["group"], record["rule"])][record["tokens"]] += int(
            record["count"]
        )
    words = Index(HERE).words
    names = keep(panel)
    for (label, rule), counts in stats.items():
        joint = stats[(label, "joint")]
        if joint["n"] != counts["n"]:
            raise ValueError("Unequal denominators")
        for k in (1, 2, 3, 6):
            if (
                counts[f"hit{k}"] - joint[f"hit{k}"]
                != counts[f"win{k}"] - counts[f"loss{k}"]
            ):
                raise ValueError("Paired gains disagree")
        if label in {"sample", "visible", "visible/words", "loop/marks", "loop/words"}:
            kinds = shapes[(label, rule)]
            if kinds.total() != counts["cycle"]:
                raise ValueError("Lost cycle type")
            if rule == "joint":
                top = [
                    (" ".join(words[t] for t in decode(c)), n)
                    for c, n in kinds.most_common(4)
                ]
                print(label, counts["n"], len(kinds), top)
        if label in {"sample", "visible", "visible/words"}:
            by_book: Counter[str] = Counter()
            for name in names:
                by_book.update(stats.get((label + "/" + name, rule), {}))
            if by_book != counts:
                raise ValueError("Book totals disagree")
        if (
            label in {"loop", "visible", "visible/words", "visible/marks"}
            and rule in ACTIONS
        ) and (
            counts["cycle"]
            != counts["n"] - counts["changed"] + counts["same"] + counts["other"]
        ):
            raise ValueError("Missing changed cycle")
    return stats


def comparison(stats: Summary, group: str, a: str, b: str, metric: str) -> None:
    """Count book signs without treating overlapping prefixes as independent trials."""
    names = [g for g, k in stats if g.startswith(group + "/pg") and k == a]
    diff = [stats[(g, a)][metric] - stats[(g, b)][metric] for g in names]
    expected = stats[(group, a)][metric] - stats[(group, b)][metric]
    if sum(diff) != expected:
        raise ValueError("Mismatched effects")
    print(
        group,
        a,
        b,
        metric,
        expected,
        len(diff),
        sum(t > 0 for t in diff),
        sum(t < 0 for t in diff),
        max(diff),
        min(diff),
    )


def digest(panel: str) -> None:
    """Hash every raw output including rejected visible candidates."""
    root = DEST / panel
    with (root / "raw.sha256").open("w", encoding="utf-8") as out:
        for book in keep(panel):
            path = root / (book + ".txt")
            with path.open("rb") as source:
                key = hashlib.file_digest(source, "sha256")
            print(key.hexdigest(), path, sep="  ", file=out)


def audit(panel: str) -> None:
    """Report per-volume evidence for a change in alignment."""
    stats = verify(panel)
    for group in ("sample", "visible/words"):
        for a, b in (
            ("cycle", "joint"),
            ("before", "joint"),
            ("before", "cycle"),
            ("before", "inside"),
            ("shift", "cycle"),
            ("after", "shift"),
        ):
            for metric in ("end", "hit1", "hit2"):
                comparison(stats, group, a, b, metric)
    digest(panel)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("panel", choices=("dev", *PANELS))
    audit(cli.parse_args().panel)
