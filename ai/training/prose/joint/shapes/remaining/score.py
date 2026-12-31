"""Score the archived decisions on every activation and recover total changes."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.shapes.check.origins import Positions
from ai.training.prose.joint.shapes.check.replay import BASE, Comparison, check
from ai.training.prose.joint.shapes.check.sample import WORK
from ai.training.prose.joint.shapes.check.scores import totals
from ai.training.prose.joint.shapes.remaining.issue import OUTPUT
from ai.training.prose.joint.shapes.remaining.rules import (
    ABSENT,
    NAMES,
    PRIMARY,
    Forecast,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.joint.shapes.check.openings import Words

SIX = Struct("<6I")
DIRECT = ("short", "strong")
SPACING = (*DIRECT, "single_votes", "loose_votes", "moved_votes", "touching")
ORDER = (*DIRECT, "latest", "late_vote")
type Scores = dict[tuple[str, str], Comparison]


def alternatives(f: Forecast) -> dict[str, int]:
    """Compare each control with the same signed vote on all survivors."""
    values = dict(zip(NAMES, f.answers, strict=True))
    values["short"] = values.pop("first")
    del values["triple_votes"]
    values["latest"] = f.retained[-1]
    values["original"] = f.original
    if f.strong != ABSENT:
        values["strong"] = f.strong
    return values


def order(f: Forecast) -> str:
    """Compare endpoint votes among all remaining candidates."""
    count = "two" if len(f.retained) == 2 else "many"
    direction = "early" if f.early > f.late else "late" if f.late > f.early else "even"
    return f"{count}_{direction}"


def groups(
    f: Forecast, *, clear: bool, lexical: bool, first: bool
) -> Iterator[tuple[str, tuple[str, ...]]]:
    """Define subsets from the recorded choices and exposure checks alone."""
    yield f"w{f.width}", SPACING
    if clear:
        yield "clear", SPACING
    if lexical:
        yield "lexical", SPACING
    if first:
        yield "first_on_page", DIRECT
    if f.pairs:
        yield "all_pairs", SPACING
    if 0 in f.retained:
        yield "end_offered", DIRECT
    if len(f.retained) < f.offered:
        yield "filtered", (*DIRECT, "original")
    yield "two" if len(f.retained) == 2 else "many", ORDER
    yield order(f), ORDER
    yield "unique" if f.leaders == 1 else "tied", ORDER
    if f.answers[PRIMARY] in f.retained[1:-1]:
        yield "middle", ORDER
    if f.strong == ABSENT:
        return
    if f.strong == f.retained[0]:
        yield "strong_same", DIRECT
    elif f.strong in f.retained:
        yield "strong_other", DIRECT
    else:
        yield "strong_outside", DIRECT


def add(
    results: Scores,
    f: Forecast,
    article: int,
    truth: int,
    subsets: Iterator[tuple[str, tuple[str, ...]]],
) -> None:
    """Record exact paired changes and article totals on a common denominator."""
    values = alternatives(f)
    trial = f.answers[PRIMARY]
    available = truth in f.retained
    for name, refs in (("remaining", tuple(values)), *subsets):
        for ref in refs:
            if ref != "strong" or f.strong != ABSENT:
                results[(name, ref)].add(
                    article, truth, values[ref], trial, available=available
                )


def score(data: str, root: Path, positions: Positions) -> Scores:
    """Read the author's next Mass only after decisions have been saved."""
    labels = (root / "dev" / "letters").read_bytes()
    exposure = memoryview((root / "overlap" / "dev.rows").read_bytes()).cast("I")
    seen: set[int] = set()
    prior = -1
    results: Scores = defaultdict(Comparison)
    with (
        (OUTPUT / data / "decisions").open(encoding="ascii") as records,
        positions.text.open("rb") as text,
    ):
        for line in records:
            f = Forecast.decode(line)
            row = positions.row(f.request)
            article = positions.pages[row]
            start = f.request + row + 3 - 5
            if (
                f.request <= prior
                or start < positions.starts[row]
                or not positions.includes(article)
            ):
                raise ValueError("Invalid request")
            prior = f.request
            text.seek(start * 4)
            *visible, y = SIX.unpack(text.read(SIX.size))
            check(f.visible, tuple(visible), "visible", f.request)
            selected = groups(
                f,
                clear=not any(exposure[2 * row : 2 * row + 2]),
                lexical=all(labels[i] for i in f.visible + f.retained),
                first=article not in seen,
            )
            add(results, f, article, int(y), selected)
            seen.add(article)
    return results


def overall(x: Comparison, size: tuple[int, int], baseline: int) -> Words:
    """Use the reference answer on every opening outside the activation set."""
    inactive = baseline - x.before
    if not 0 <= inactive <= size[1] - x.n:
        raise ValueError("Inconsistent reference total")
    return (*size, inactive + x.possible, baseline, inactive + x.after, *x.row()[5:])


def partitions(results: Scores, *, strong: bool) -> None:
    """Check exhaustive group totals separately for the two references."""
    for ref in DIRECT if strong else ("short",):
        tests = [
            ("w1", "w2", "w3"),
            ("two", "many"),
            (
                "two_early",
                "two_even",
                "two_late",
                "many_early",
                "many_even",
                "many_late",
            ),
            ("unique", "tied"),
        ]
        if strong:
            tests.append(("strong_same", "strong_other", "strong_outside"))
        target = results[("remaining", ref)].row()[1:8]
        for names in tests:
            rows = [results.get((name, ref), Comparison()).row()[1:8] for name in names]
            observed = tuple(sum(row[i] for row in rows) for i in range(7))
            check(target, observed, f"{ref} groups {names}", -1)


def verify(data: str, results: Scores, size: tuple[int, int]) -> dict[str, int]:
    """Reconcile every parent width and every active row against coverage counts."""
    with (WORK / data / "report").open(encoding="utf-8") as source:
        parent = {
            (x["group"], x["method"]): x for x in csv.DictReader(source, delimiter="\t")
        }
    n = 0
    with (OUTPUT / data / "coverage.tsv").open(encoding="ascii") as counts:
        for row in csv.DictReader(counts, delimiter="\t"):
            group = "w" + row["width"]
            active = results.get((group, "short"), Comparison()).n
            if (
                active != int(row["remaining"])
                or row["ties"] != parent[(group, "first")]["n"]
            ):
                raise ValueError(f"Wrong coverage at {group}")
            n += active
    if not n or n != results[("remaining", "short")].n:
        raise ValueError("Missing activations")
    partitions(results, strong=data == "dev")
    for ref in DIRECT if data == "dev" else ("short",):
        # No direct count can eliminate any candidate at W one.
        pair = results[("w1", ref)]
        old = parent[("w1", ref)]
        check(
            (
                int(old["n"]),
                int(old["correct"]),
                int(parent[("w1", "triple_votes")]["correct"]),
            ),
            (pair.n, pair.before, pair.after),
            f"unchanged w1 {ref}",
            -1,
        )
    original = parent[("all", "first")]
    check(size, (int(original["pages"]), int(original["n"])), "denominator", -1)
    return {
        ref: int(parent[("all", ref)]["correct"])
        for ref in DIRECT
        if ("all", ref) in parent
    }


def report(data: str) -> None:
    """Write a single table keeping the proposed primary answer fixed."""
    pilot = data == "pilot"
    root = BASE / "pilot" / "prose" if pilot else BASE
    positions = Positions(root / "dev", pilot=pilot)
    results = score(data, root, positions)
    size = totals(positions)
    baselines = verify(data, results, size)
    with (OUTPUT / data / "report.tsv").open("w", encoding="ascii") as target:
        table = csv.writer(target, delimiter="\t", lineterminator="\n")
        table.writerow(
            (
                "group",
                "reference",
                "pages",
                "n",
                "available",
                "base",
                "joint",
                "changed",
                "gain",
                "loss",
                "pages_up",
                "pages_down",
                "max_page",
                "min_page",
            )
        )
        for ref, correct in baselines.items():
            table.writerow(
                ("all", ref, *overall(results[("remaining", ref)], size, correct))
            )
        for key, x in sorted(results.items()):
            table.writerow((*key, *x.row()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=("pilot", "dev"))
    report(parser.parse_args().data)
