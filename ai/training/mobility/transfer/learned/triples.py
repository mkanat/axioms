"""Explore the positional warning on an already judged composition census."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.mobility.transfer.compose.books.run import decisions, selected

from .local import group
from .place import choices, read_train
from .score import export

if TYPE_CHECKING:
    from ai.training.mobility.transfer.compose.run import Case

    from .place import Sides


def passes(row: Case, mask: int, e: Sides, *, result: bool) -> bool:
    """Compare immediate neighbors before or after all applicable changes."""
    t = row.original.copy()
    edits = [i for j, i in enumerate(row.edits) if mask & (1 << j)]
    if result:
        for i in edits:
            t[i] = row.changed[i]
    for i in edits:
        if i and i + 1 < len(t):
            if (
                group(e, row.original[i], row.changed[i], t[i - 1], t[i + 1])
                == "A-only"
            ):
                return False
        else:
            a, b = row.original[i], row.changed[i]
            if i and t[i - 1] in e.before[a] and t[i - 1] not in e.before[b]:
                return False
            if i + 1 < len(t) and t[i + 1] in e.after[a] and t[i + 1] not in e.after[b]:
                return False
    return True


def main() -> None:
    """Show grammatical triples discarded and retained by each screen."""
    sample = selected()
    _, ex = read_train({n: choices(n) for n in (1, 10, 100)})
    grades, agreed = decisions(sample)
    counts: dict[tuple[str, int, bool], Counter[str]] = {}
    out: list[list[str | float | int]] = []
    for row in sample:
        for mask in range(1, 8):
            original = passes(row, mask, ex[100], result=False)
            final = passes(row, mask, ex[100], result=True)
            for label, ok in (
                ("original", original),
                ("result", final),
                ("both", original and final),
            ):
                count = counts.setdefault((label, mask.bit_count(), ok), Counter())
                g = grades[row.doc][mask]
                count[g] += 1
                if mask in agreed[row.doc]:
                    count["both" + g] += 1
            if mask == 7:
                out.append(
                    [row.doc, row.number, int(original), int(final), grades[row.doc][7]]
                )
    export("triple-flags", "doc row original result verdict", out)
    report = []
    for (label, k, ok), totals in sorted(counts.items()):
        n = sum(totals[g] for g in "PFU")
        report.append(
            [
                label,
                k,
                int(ok),
                n,
                *(totals[g] for g in ("P", "F", "U", "bothP", "bothF")),
                round(100 * totals["P"] / n, 3),
            ]
        )
    export(
        "triple-results",
        "context edits admit n pass fail unsure both_pass both_fail rate",
        report,
    )


if __name__ == "__main__":
    main()
