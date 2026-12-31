"""Describe the saved training tables without changing their proposals or contests."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.simple.mobility.answers import discovery_counts
from ai.training.simple.mobility.corroborate import (
    HERE,
    assignments,
    lexicons,
    spelling,
)
from ai.training.simple.mobility.shared import SCOPES, summaries
from ai.training.simple.mobility.snapshot import RECORDS

if TYPE_CHECKING:
    from ai.training.simple.mobility.corroborate import Key
    from ai.training.simple.mobility.positions import Entry


def discoveries(tables: dict[str, list[Entry]]) -> None:
    """Separate first observation of a pair from its first publication."""
    main = tables["paired"]
    hits = discovery_counts(main)
    earlier = {
        "weaker": {spelling(e) for e in tables["weak"] if e.round == 1},
        **{
            name: {spelling(e) for e in tables[name]}
            for name in ("swapped", "skip1", "skip3")
        },
    }
    with (RECORDS / "origins.tsv").open("w", encoding="utf-8") as f:
        print(
            "published",
            "first_seen",
            "links",
            "multiword",
            "support",
            "eventual",
            "minimum_support",
            "lacked_variety",
            *earlier,
            sep="\t",
            file=f,
        )
        for stage in range(1, 4):
            for first in range(1, stage + 1):
                pairs = [
                    (e, h)
                    for e, h in zip(main, hits, strict=True)
                    if e.round == stage and h[first - 1] and not any(h[: first - 1])
                ]
                keys = {spelling(e) for e, _ in pairs}
                print(
                    stage,
                    first,
                    len(keys),
                    sum(len(e.x) + len(e.y) > 2 for e, _ in pairs),
                    sum(e.support for e, _ in pairs),
                    sum(h[-1] for _, h in pairs),
                    sum(e.support == 3 for e, _ in pairs),
                    sum(stage > 1 and h[stage - 2] >= 3 for _, h in pairs),
                    *(len(keys & values) for values in earlier.values()),
                    sep="\t",
                    file=f,
                )


def compared(
    sample: str, rounds: dict[Key, int]
) -> dict[tuple[int, int, str], Counter[int]]:
    """Read only the fully matched assignments and the reverse use of terms."""
    rivals = list(assignments(HERE / "rivals.tsv"))
    counts: defaultdict[tuple[int, int, str], Counter[int]] = defaultdict(Counter)
    with (HERE / f"common-{sample}.tsv").open(encoding="utf-8") as src:
        for raw in src:
            row = list(map(int, raw.split("\t")))
            rival = rivals[row[0]]
            stage = rounds[rival.a]
            if stage != rounds[rival.b]:
                raise ValueError("Unmatched publication rounds")
            if rival.kind != "both" or row[2] != 1:
                continue
            for key, sign in summaries(row, rival):
                _, reach, _, metric, scope, unit = key
                if scope == "all" and unit == "share":
                    counts[(stage, reach, metric)][sign] += 1
    return counts


def reuse(rounds: dict[Key, int]) -> None:
    """Disaggregate the most closely matched assignments by publication round."""
    with (RECORDS / "second-use.tsv").open("w", encoding="utf-8") as f:
        print(
            "titles",
            "published",
            "distance",
            "metric",
            "wins",
            "ties",
            "losses",
            sep="\t",
            file=f,
        )
        for sample in SCOPES:
            counts = compared(sample, rounds)
            for fields, counter in sorted(counts.items()):
                print(
                    sample,
                    *fields,
                    counter[1],
                    counter[0],
                    counter[-1],
                    sep="\t",
                    file=f,
                )


def main() -> None:
    """Write summaries only. All assignments, thresholds and counts are on disk."""
    tables = lexicons()
    RECORDS.mkdir(parents=True, exist_ok=True)
    discoveries(tables)
    reuse({spelling(e): e.round for e in tables["paired"]})


if __name__ == "__main__":
    main()
