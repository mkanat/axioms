"""Keep the letters covered by the original two units after refining divisions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.unspaced_rewrite import (
    edge_books,
    edge_explain,
    edge_next,
    edge_right,
    edges,
)
from ai.training.unspaced_rewrite.learn import WORK, Source
from ai.training.wordspaces import run

if TYPE_CHECKING:
    from collections.abc import Iterable


def followers(
    training: Iterable[run.Row], targets: set[run.Row]
) -> dict[run.Row, Counter[bytes]]:
    """Count position +1 for the requested three- and four-unit Collections."""
    if any(len(key) not in {3, 4} for key in targets):
        raise ValueError("Expected extra context after dividing one or two units")
    table = {key: Counter[bytes]() for key in targets}
    last = {key[-1] for key in targets}
    for row in training:
        for i in range(3, len(row)):
            if row[i - 1] not in last:
                continue
            for size in (3, 4):
                if i >= size and (counts := table.get(row[i - size : i])) is not None:
                    counts[row[i]] += 1
    return table


def write(part: str) -> None:
    """Save every wider prediction before reading the reference or answer."""
    policy = edge_right.read(part)[0]
    folder = WORK / part / "next"
    origins: dict[str, list[run.Row]] = {}
    requested: set[run.Row] = set()
    for panel in edge_next.PANELS:
        prompts = run.projected(folder / f"{panel}.initial")
        origins[panel] = list(edge_next.divide((row[-2:] for row in prompts), policy))
        for key in origins[panel]:
            if len(key) >= 3:
                requested.update((key, key[-3:]))
    training = run.projected(Source("inferred", part).path("train"))
    table = followers(edge_next.divide(training, policy), requested)
    print(part, "distinct wider origins", len(table))
    for panel, queries in origins.items():
        with (folder / f"{panel}.span.tsv").open("wb") as out:
            for query in queries:
                fields = [str(len(query)).encode("ascii")]
                for key in (query[-3:], query):
                    counts = table.get(key, Counter())
                    fields.extend(
                        (
                            str(counts.total()).encode("ascii"),
                            b" ".join(sorted(run.winners(counts))),
                        )
                    )
                out.write(b"\t".join(fields) + b"\n")


def score(part: str, panel: str, examples: set[int]) -> None:
    """Use the two-unit decision on every prompt without a wider witness."""
    policy = edge_right.read(part)[0]
    counts: Counter[str] = Counter()
    evidence: Counter[str] = Counter()
    totals: dict[str, list[float]] = defaultdict(lambda: [0.0] * 4)
    samples = edge_explain.samples(part, panel, policy)
    with (WORK / part / "next" / f"{panel}.span.tsv").open("rb") as decisions:
        for i, (trial, line) in enumerate(zip(samples, decisions, strict=True)):
            width, _, three, n, same = line.split(b"\t")
            old, *_, pair = trial.choices
            options = (old, pair, three.split() or pair, same.split() or pair)
            name = edge_explain.origin(trial.before, trial.after, trial.gold)
            for group in ("all", name, f"width.{int(width)}"):
                counts[group] += 1
                evidence[group] += int(n) > 0
                for j, group_choices in enumerate(options):
                    if trial.answer in group_choices:
                        totals[group][j] += 1 / len(group_choices)
            if panel == "test" and i + 1 in examples:
                print(i + 1, trial.after[-int(width) :], int(n), options, trial.answer)
    print(part, panel, "trials wider-witnesses initial two three equal-span")
    for key, n in sorted(counts.items()):
        print(key, n, evidence[key], *(f"{v:.4f}" for v in totals[key]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    parser.add_argument("--trace", type=int, nargs="*", default=[])
    parser.add_argument("step", choices=["write", "score"])
    args = parser.parse_args()
    dataset = edge_books.PART if args.books else edges.PART
    if args.step == "write":
        write(dataset)
    else:
        for split in edge_next.PANELS:
            score(dataset, split, set(args.trace))
