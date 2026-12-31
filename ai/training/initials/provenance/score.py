"""Compare saved completions under different tests of preceding evidence."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.provenance.audit import load
from ai.training.initials.provenance.tally import folded, label
from ai.training.initials.score import Comparison, records

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.provenance.audit import Counts, Results
    from ai.training.initials.provenance.tally import Label
    from ai.training.initials.score import Row


METHODS = ("literal", "case", "skip", "simple", "few", "frequent", "revised", "mix")
OPEN = (
    "literal",
    "caps",
    "skip",
    "simple",
    "few",
    "frequent",
    "equal",
    "revised",
    "prefer",
)
PAIRS = (
    ("prefer", "literal"),
    ("prefer", "revised"),
    ("revised", "literal"),
    ("revised", "skip"),
    ("revised", "equal"),
)


def first_absence(long_count: int, opening: int, whole: int) -> str:
    """Classify by the first unobserved Collection with L at its left edge."""
    if not 0 <= whole <= opening <= long_count:
        raise ValueError("An extension occurred more often than its beginning")
    if not long_count:
        return "missing_L"
    if not opening:
        return "missing_open"
    if not whole:
        return "missing_whole"
    return "witnessed"


def aligned(flags: tuple[str, ...], c: list[Counts]) -> Iterator[str]:
    """Partition on both exact and folded evidence for the full Collection."""
    _, long_name, _, pair = c
    if ("reused" in flags) != bool(pair.exact.n) or ("new_pair" in flags) != (
        pair.exact.n == 0
    ):
        raise ValueError("Complete definition disagrees with prior alignment")
    exact = first_absence(*(x.exact.n for x in c[1:]))
    result = first_absence(*(x.folded.n for x in c[1:]))
    yield "exact_" + exact
    yield result
    if long_name.folded.n and not long_name.exact.n:
        yield "case_L"
    if pair.folded.n:
        if not pair.exact.n:
            yield "case_whole"
        n = pair.folded.n
        yield "once" if n == 1 else "two_to_nine" if n < 10 else "ten_or_more"
    else:
        yield "new"


def joint(
    item: Label, flags: tuple[str, ...], c: list[Counts], visited: set[Words]
) -> Iterator[str]:
    """Check both individual spellings, with one result per new pair as a control."""
    w = c[0]
    long_name = c[1]
    if not long_name.exact.n and not w.exact.n:
        yield "exact_joint"
    if not long_name.folded.n:
        current = folded((*item.long, item.short))
        if current not in visited:
            yield "distinct_missing_L"
            visited.add(current)
        if "clear" in flags:
            yield "clear_missing_L"
        if not w.folded.n:
            yield "joint"
            if "fresh" in flags:
                yield "fresh_joint"
        else:
            yield "known_w_missing_L"
    if not w.folded.n:
        yield "aligned_missing_w"


def memberships(
    row: Row, item: Label, counts: Results, visited: set[Words]
) -> Iterator[str]:
    """Keep the separate short word even for those without a projected long form."""
    flags = row.location.groups
    c = [counts[q] for q in item.queries()]
    w = c[0]
    if ("novel" in flags) != (w.exact.n == 0) or ("folded" in flags) != (
        w.folded.n == 0
    ):
        raise ValueError("Short spelling disagrees with background inventory")
    yield "form"
    if not w.folded.n:
        yield "missing_w"
    elif not w.exact.n:
        yield "case_w"
    if not item.long:
        if "unaligned" not in flags:
            raise ValueError("Expected an unaligned form")
        yield "unaligned"
        if not w.folded.n:
            yield "unaligned_missing_w"
        return
    yield "aligned"
    yield from aligned(flags, c)
    yield from joint(item, flags, c, visited)


def report(split: str, limit: int) -> None:
    """Preserve occurrence denominators across the three tasks and alternatives."""
    counts = load(split)
    totals: Counter[str] = Counter()
    available: dict[str, Counter[str]] = defaultdict(Counter)
    comparisons: dict[tuple[str, str, str], Comparison] = defaultdict(Comparison)
    visited: set[Words] = set()
    shown = 0
    names_by_mode = [
        METHODS,
        *(tuple(mode + m for m in OPEN) for mode in ("z.", "pair.")),
    ]
    required = {name for part in names_by_mode for name in part}
    for row in records(split):
        if required:
            if not required.issubset(row.outputs):
                raise ValueError("Missing output columns")
            required.clear()
        item = label(row.example)
        if item is None:
            continue
        target = item.short + " )"
        out = row.outputs
        success = [
            name
            for name, w in out.items()
            if "#" not in name
            and w == (target if name.startswith("pair.") else item.short)
        ]
        groups = tuple(memberships(row, item, counts, visited))
        if "joint" in groups and shown < limit:
            print(
                "joint",
                row.location.page,
                row.example.row,
                row.example.column,
                " ".join(item.long),
                target,
                out["pair.revised"],
                sep="\t",
            )
            shown += 1
        for g in groups:
            totals[g] += 1
            available[g].update(success)
            for writer, method in PAIRS:
                comparisons[(g, writer, method)].add(
                    row.location.page,
                    out["pair." + writer],
                    out["pair." + method],
                    target,
                )
    for names in names_by_mode:
        print("group", "count", *names, sep="\t")
        for g, n in totals.items():
            print(g, n, *(available[g][name] for name in names), sep="\t")
    print(
        "group",
        "writer",
        "vs",
        "changed",
        "gain",
        "loss",
        "net",
        "wins",
        "ties",
        "losses",
        "omit_min",
        "omit_max",
        sep="\t",
    )
    for (g, writer, m), comparison in comparisons.items():
        print(g, writer, m, *comparison.totals(), sep="\t")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=("dev", "test"), default="dev")
    cli.add_argument("--examples", type=int, default=0)
    args = cli.parse_args()
    report(args.split, args.examples)
