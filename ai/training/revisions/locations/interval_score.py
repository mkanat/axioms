"""Compare the interval follow-up to the stronger count control on identical prompts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.revisions.audit import priority
from ai.training.revisions.locations.interval import METHODS, read
from ai.training.revisions.locations.score import groups, panel, records
from ai.training.revisions.locations.write import METHODS as ORIGINAL
from ai.training.revisions.locations.write import SCOPE, base, pages

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.locations.interval import Decision
    from ai.training.revisions.locations.score import Reply, Result

type Key = tuple[int, int]


def paired(work: Path, records_by_position: dict[Key, Decision]) -> Iterator[Reply]:
    """Require unchanged question order and the same ordinal replies at every site."""
    original = ORIGINAL.index("ordinal")
    for a, b in zip(records(work), read(work), strict=True):
        if (
            a.old != b.old
            or a.at != b.at
            or a.new != b.new
            or a.proposals[original : original + 2] != b.positions[:2]
        ):
            raise ValueError("Unpaired interval record")
        records_by_position[(a.old, a.at)] = b
        yield a


class Totals:
    """Compare all competing locations with the same method before and after refinement."""

    def __init__(self) -> None:
        """Count paired hits, including changes between a proposal and abstention."""
        self.rows: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.steps: Counter[int] = Counter()
        self.origin_counts: Counter[str] = Counter()

    def exposure(self, reply: Decision) -> None:
        """Count how many positions entered in further rounds."""
        self.steps[reply.rounds] += 1
        self.origin_counts["initial"] += reply.initial
        self.origin_counts["one"] += reply.added
        self.origin_counts["later"] += reply.later

    def count(self, section: str, query: Result, reply: Decision) -> None:
        """Tally changes relative to the frozen stronger comparison."""
        good = {
            k
            for k, q in zip(METHODS, reply.positions, strict=True)
            if (query.j, q) in query.present
        }
        for method, pos in zip(METHODS, reply.positions, strict=True):
            row = self.rows[(section, method)]
            right = method in good
            row["n"] += 1
            row["issued"] += pos >= 0
            row["correct"] += right
            row["wrong"] += pos >= 0 and not right
            row["gain_ordinal"] += right and "ordinal" not in good
            row["lose_ordinal"] += not right and "ordinal" in good
            row["gain_one"] += right and "one" not in good
            row["lose_one"] += not right and "one" in good
            row["gain_primary"] += right and "last" not in query.hits
            row["lose_primary"] += not right and "last" in query.hits
            row["gain_interval"] += right and "interval" not in good
            row["lose_interval"] += not right and "interval" in good

    def publish(self, work: Path) -> None:
        """Keep forecasts in local scratch and publish the summary tables."""
        columns = list(self.rows[("all", "interval")])
        with (work / "interval-scores.tsv").open("w", encoding="ascii") as output:
            print("sample", "method", *columns, sep="\t", file=output)
            for (section, method), row in sorted(self.rows.items()):
                print(
                    section, method, *(row[k] for k in columns), sep="\t", file=output
                )
        with (work / "interval-rounds.tsv").open("w", encoding="ascii") as output:
            for n, total in sorted(self.steps.items()):
                print("steps", n, total, sep="\t", file=output)
            for k, total in sorted(self.origin_counts.items()):
                print("origins", k, total, sep="\t", file=output)


def run(split: str, scope: str) -> None:
    """Pair before scoring to verify the same question list and old-row selection."""
    work = base(split, scope)
    records_by_key: dict[Key, Decision] = {}
    replies = paired(work, records_by_key)
    totals = Totals()
    for source in pages(split, scope):
        selected = panel(source, replies, scope)
        if selected:
            first = min(selected, key=lambda item: priority("first", item.offer.old))
            for question in selected:
                forecast = records_by_key[(question.offer.old, question.offer.at)]
                totals.exposure(forecast)
                for label in groups(question, source, first=question is first):
                    totals.count(label, question, forecast)
        records_by_key.clear()
    if next(replies, None):
        raise ValueError("Excess replies")
    totals.publish(work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scope", choices=SCOPE, default="full")
    args = parser.parse_args()
    run(args.split, args.scope)
