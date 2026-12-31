"""Count distinct evidence among repairs and mistakes due to a single withdrawal."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.locations.construct import records, score, write
from ai.training.revisions.locations.construct.observations import ask, grade, issue

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.locations.construct.write import Action

METHODS = (
    "veto",
    "any",
    "majority",
    "changed",
    "wide",
    "reverse",
    "anywhere",
    "mass",
)
type Group = tuple[str, str, str, str]


class Context(NamedTuple):
    """Keep all three components to avoid conflating different intervals."""

    left: str
    donor: str
    right: str

    def content(self) -> str:
        """Separate signs without requiring any vocabulary or grammar."""
        if any(c.isalpha() for c in self.donor):
            return "letters"
        if any(c.isdigit() for c in self.donor):
            return "digits"
        return "marks"


def contexts(first: Action, questions: Iterator[str]) -> dict[int, Context]:
    """Walk the same visible gaps in order, skipping unexamined widths."""
    result = {}
    for gap, words in ask.eligible(first):
        n, _, a, span, b, _ = next(questions).split("\t")
        if int(n) != gap or len(span.split()) != len(words):
            raise ValueError("Unmatched donor position or width")
        result[gap] = Context(a, span, b)
    return result


@dataclass
class Distribution:
    """Keep donor and interval counts for a single withdrawal."""

    donors: Counter[str] = field(default_factory=Counter)
    contexts: Counter[Context] = field(default_factory=Counter)

    def add(self, context: Context) -> None:
        """Count one occurrence of the two spellings."""
        self.donors[context.donor] += 1
        self.contexts[context] += 1

    def amounts(self) -> tuple[int, ...]:
        """Share only numeric counts, which do not depend on tie order."""
        values = [self.donors.total()]
        for counter in (self.donors, self.contexts):
            most = [n for _, n in counter.most_common(10)]
            values.extend((len(counter), most[0], sum(most)))
        return tuple(values)


@dataclass
class Results:
    """Verify paired outcomes and report concentration by evaluation stratum."""

    totals: score.Table = field(
        default_factory=lambda: score.Table(
            ("case", "sample", "method"),
            (
                "pages",
                "affected",
                "removed",
                "gain",
                "loss",
                "one",
                "one_gain",
                "one_loss",
            ),
        )
    )
    by_type: dict[Group, Distribution] = field(
        default_factory=lambda: defaultdict(Distribution)
    )

    def add(
        self,
        case: str,
        item: records.Entry,
        plan: dict[str, set[int]],
        questions: Iterator[str],
    ) -> None:
        """Reconstruct the two outputs, retaining all instances with multiple withdrawals."""
        first = item.answer.choices()["primary"]
        lookup = contexts(first, questions)
        original = write.construct(item.y, first) == item.full
        for name in METHODS:
            removed = plan[name]
            if not removed <= lookup.keys():
                raise ValueError("Unexpected withdrawal")
            action = tuple(edit for edit in first if edit[0] not in removed)
            now = write.construct(item.y, action) == item.full if removed else original
            count = len(removed)
            gain, loss = now and not original, original and not now
            vector = (
                1,
                bool(count),
                count,
                gain,
                loss,
                count == 1,
                gain and count == 1,
                loss and count == 1,
            )
            for sample in ("all", item.when):
                self.totals.record((case, sample, name), vector)
            if count == 1 and (gain or loss):
                outcome = "gain" if gain else "loss"
                context = lookup[next(iter(removed))]
                for sample in ("all", item.when, context.content()):
                    self.by_type[(case, sample, name, outcome)].add(context)

    def check(self, source: Path) -> None:
        """Require all single and multiple comparisons to reproduce the original scores."""
        labels = ("pages", "affected", "removed", "gain_primary", "loss_primary")
        rows = set(self.totals.values)
        with source.open(encoding="ascii") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                key = (row["case"], row["sample"], row["method"])
                if key not in rows:
                    continue
                observed = self.totals.values[key]
                if observed[:5] != [int(row[field]) for field in labels]:
                    raise ValueError("Disagreement with lead totals")
                for outcome, count in zip(("gain", "loss"), observed[6:], strict=True):
                    item = self.by_type.get((*key, outcome))
                    if count != (item.donors.total() if item else 0):
                        raise ValueError("Unassigned single comparison")
                rows.remove(key)
        if rows:
            raise ValueError("Missing reference totals")

    def publish(self, work: Path) -> None:
        """Put single-withdrawal counts beside the needed denominators."""
        self.check(work / "scores.tsv")
        self.totals.publish(work / "withdrawals.tsv")
        labels = (
            "pages",
            "donors",
            "most_donor",
            "ten_donors",
            "contexts",
            "most_context",
            "ten_contexts",
        )
        table = score.Table(("case", "sample", "method", "outcome"), labels)
        for key, group in self.by_type.items():
            table.record(key, group.amounts())
        table.publish(work / "concentration.tsv")


def run(split: str) -> None:
    """Read the answer labels only for scoring the existing decisions."""
    results = Results()
    work = grade.BASE / split
    with (
        (work / "questions").open(encoding="utf-8") as questions,
        (work / "decisions").open(encoding="ascii") as plans,
    ):
        for case in grade.PRESENTATIONS:
            for item in records.records(split, case):
                results.add(case, item, issue.read(next(plans)), questions)
        if next(questions, None) or next(plans, None):
            raise ValueError("Trailing questions or plans")
    results.publish(work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
