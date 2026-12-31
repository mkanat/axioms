"""Read the sealed decisions and report exact outcomes, including ties and misses."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING

from ai.training.revisions.reuse.choices import Local
from ai.training.revisions.reuse.issue import arguments, folder, shards
from ai.training.revisions.reuse.measure import Report
from ai.training.revisions.reuse.reveal import joined

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path


type Row = tuple[str | int, ...]


def table(path: Path, fields: str, data: Iterable[Row]) -> None:
    """Write raw counts so percentages and denominators can be recomputed."""
    names = fields.split()
    with path.open("w", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        out.writerow(names)
        for r in data:
            if len(r) != len(names):
                raise ValueError("Missing score column")
            out.writerow(r)


def totals(report: Report) -> Iterator[Row]:
    """Include every actual and proposed article independently of success."""
    fields = [
        "pages",
        "articles_with_rows",
        "asked",
        "new_rows",
        "opportunities",
        "positions",
        "with_opportunities",
        "answered_by_copy",
    ]
    for period, t in sorted(report.parts.items()):
        yield period, *(t.stats[label] for label in fields)


def methods(report: Report) -> Iterator[Row]:
    """Check alternative-page deltas against the paired comparison with Signed."""
    fields = [
        "pages",
        "changed",
        "gains",
        "losses",
        "up",
        "down",
        "best",
        "worst",
        "win",
        "lose",
        "both",
        "neither",
    ]
    for period, t in sorted(report.parts.items()):
        primary = t.methods["signed"]
        for rule, pages in sorted(t.pages.items()):
            s = t.methods[rule]
            net = s["gains"] - s["losses"]
            if net - (primary["gains"] - primary["losses"]) != pages["extra"]:
                raise ValueError("Different paired page sum")
            if s["changed"] != sum(s[k] for k in ("win", "lose", "both", "neither")):
                raise ValueError("Different response counts")
            yield (
                period,
                rule,
                *(s[k] for k in fields),
                t.stats["answered_by_copy"] + net,
                pages["up"],
                pages["down"],
            )


def local_scores(local: Local) -> Iterator[Row]:
    """Resolve only local exchanges with unique places in both versions."""
    for name in sorted({s for s, _ in local.portion}):
        yes, no, pending = (local.portion[(name, j)] for j in (1, 0, -1))
        yield name, yes + no + pending, yes, no, pending


def comparisons(local: Local) -> Iterator[Row]:
    """Award one point to a correct choice and half to a tie, retaining all nine cells."""
    order = (1, 0, -1)
    for group, name in sorted({(g, m) for g, m, _, _ in local.arm}):
        cells = [local.arm[(group, name, x, y)] for x in order for y in order]
        win, tie, lose = (sum(cells[k::3]) for k in range(3))
        yield group, name, sum(cells), win, tie, lose, *cells


def summary(path: Path, report: Report, local: Local) -> None:
    """Report whole rows, membership, partial changes and two-use assignments."""
    table(
        path / "competition.tsv",
        "group offers old same_page unrelated unresolved",
        (
            (
                group,
                results.total(),
                results["x"],
                results["y"],
                results["z"],
                results["unresolved"],
            )
            for group, results in sorted(local.rivals.items())
        ),
    )
    table(
        path / "totals.tsv",
        "period pages with_rows old_rows new_rows candidate_rows places candidates copy",
        totals(report),
    )
    table(
        path / "rows.tsv",
        "period rule pages changed gains losses up down best worst win lose both neither correct above_signed below_signed",
        methods(report),
    )
    table(
        path / "local.tsv",
        "rule placed changed unchanged unresolved",
        local_scores(local),
    )
    table(
        path / "choices.tsv",
        "group rule pages win tie lose WW WT WL TW TT TL LW LT LL",
        comparisons(local),
    )
    table(
        path / "parts.tsv",
        "rule group gain loss both neither",
        (
            (name, g, s["gain"], s["loss"], s["both"], s["neither"])
            for (name, g), s in sorted(report.details.items())
        ),
    )
    # These spelling lists stay in the working directory for concentration audits.
    table(
        path / "spelling.tsv",
        "rule signature outcome total",
        ((*sig, n) for sig, n in sorted(report.cases.items())),
    )


def main() -> None:
    """Score sealed output only after both complete files exist."""
    args = arguments(__doc__)
    path = folder(args.run, paired=args.paired)
    report = Report()
    local = Local()
    for record, truth in joined(path, shards(args.sample), paired=args.paired):
        report.page(record, truth, paired=args.paired)
        local.page(record, truth, paired=args.paired)
    summary(path, report, local)


if __name__ == "__main__":
    main()
