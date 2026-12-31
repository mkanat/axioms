"""Compare the already written forecasts, with one queried occurrence per old paragraph."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.revisions.audit import priority
from ai.training.corpus.revisions.controls import placements
from ai.training.revisions.locations.write import METHODS, SCOPE, base, pages, selected

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.corpus.revisions.audit import Source
    from ai.training.corpus.revisions.controls import Location
    from ai.training.revisions.locations.write import Numbers


class Reply(NamedTuple):
    """One integer record from the independent writer."""

    old: int
    at: int
    new: int
    strict: int
    initial: int
    steps: int
    one: int
    two: int
    more: int
    proposals: Numbers

    def changed(self, method: str, past: str) -> bool:
        """Compare any two offers, including abstentions."""
        return (
            self.proposals[METHODS.index(method)] != self.proposals[METHODS.index(past)]
        )


def read(line: str) -> Reply:
    """Keep the exact counts from the round in which each pair was added."""
    old, p, new, strict, initial, steps, one, two, more, *items = map(int, line.split())
    if (
        len(items) != len(METHODS)
        or min(items) < -1
        or strict not in {0, 1}
        or min(old, p, initial, steps, one, two, more) < 0
        or sum(bool(n) for n in (one, two, more)) != min(steps, 3)
    ):
        raise ValueError("Inconsistent forecast")
    return Reply(old, p, new, strict, initial, steps, one, two, more, tuple(items))


def records(work: Path) -> Iterator[Reply]:
    """Read every record, including queries later omitted by the single-choice screen."""
    with (work / "positions").open(encoding="ascii") as file:
        for line in file:
            yield read(line)


class Result(NamedTuple):
    """An answered question and all locations of its queried spelling."""

    offer: Reply
    i: int
    j: int
    present: set[Location]
    hits: set[str]


def panel(source: Source, answers: Iterator[Reply], scope: str) -> list[Result]:
    """Select a marker without consulting any of its occurrences in the later text."""
    choices: dict[int, tuple[int, Reply]] = {}
    for i, p in selected(source, scope):
        reply = next(answers)
        if (reply.old, reply.at) != (source.old + i, p):
            raise ValueError("Wrong question")
        if reply.new == -1:
            if any(x != -1 for x in reply.proposals):
                raise ValueError("Answer without a paragraph")
        else:
            j = reply.new - source.new
            if not 0 <= j < len(source.y) or max(reply.proposals) >= len(source.y[j]):
                raise ValueError("Invalid coordinate")
        rank = priority("marker", source.x[i][p])
        if i not in choices or choices[i][0] > rank:
            choices[i] = (rank, reply)
    later: dict[str, set[Location]] = defaultdict(set)
    for (word,), at in placements(source.y, 1):
        later[word].add(at)
    results = []
    for i, (_, reply) in choices.items():
        actual = later[source.x[i][reply.at]]
        j = reply.new - source.new if reply.new != -1 else -1
        hits = {
            method
            for method, position in zip(METHODS, reply.proposals, strict=True)
            if (j, position) in actual
        }
        results.append(Result(reply, i, j, actual, hits))
    return results


def groups(row: Result, source: Source, *, first: bool) -> Iterator[str]:
    """Use survivor status and displacement only for supplementary checks."""
    reply = row.offer
    yield "all"
    if first:
        yield "one_per_page"
    if reply.strict:
        yield "strict"
    if reply.steps >= 2:
        yield "two_rounds"
    if reply.changed("last", "one"):
        yield "changes_after_one"
    if not row.present:
        yield "disappeared"
    if len(row.present) == 1:
        ((j, q),) = row.present
        if source.x[row.i] != source.y[j]:
            yield "changed"
        if reply.at != q and len(source.x[row.i]) - reply.at != len(source.y[j]) - q:
            yield "moved"


# Each trial is compared to the main initial and final writer. Sign counts
# aggregate an article first, treating adjacent queries as one article.
class Counts:
    """Accumulate matched comparisons including the abstentions."""

    def __init__(self) -> None:
        """Preserve method order in every row of the table."""
        self.totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.steps: Counter[int] = Counter()
        self.depth: Counter[str] = Counter()

    def page(self, items: list[Result], source: Source) -> None:
        """Tally all predicates on one page before marking a net improvement."""
        if not items:
            return
        first = min(items, key=lambda r: priority("first", r.offer.old))
        wins: Counter[tuple[str, str]] = Counter()
        for row in items:
            self.steps[row.offer.steps] += 1
            self.track(row)
            baseline = "seed" in row.hits
            final = "last" in row.hits
            for group in groups(row, source, first=row is first):
                self.add(row, group, initial=baseline, final=final)
                for method in row.hits:
                    wins[(group, method)] += 1
                wins[(group, "all")] += 1
        self.pages(wins)

    def add(self, row: Result, group: str, *, initial: bool, final: bool) -> None:
        """Count offers and recoveries at every horizon."""
        in_row = any(j == row.j for j, _ in row.present)
        for method, pos in zip(METHODS, row.offer.proposals, strict=True):
            t = self.totals[(group, method)]
            hit = method in row.hits
            t["n"] += 1
            t["somewhere"] += bool(row.present)
            t["in_row"] += in_row
            t["offer"] += pos >= 0
            t["hit"] += hit
            t["wrong"] += pos >= 0 and not hit
            t["gain_seed"] += hit and not initial
            t["lose_seed"] += initial and not hit
            t["gain_last"] += hit and not final
            t["lose_last"] += final and not hit
            t["gain_one"] += hit and "one" not in row.hits
            t["lose_one"] += "one" in row.hits and not hit

    def pages(self, wins: Counter[tuple[str, str]]) -> None:
        """Preserve pages with no hits in the denominator."""
        for group in {name for name, key in wins if key == "all"}:
            for method in METHODS:
                t = self.totals[(group, method)]
                n = wins[(group, method)]
                t["pages"] += 1
                t["up_seed"] += n > wins[(group, "seed")]
                t["down_seed"] += n < wins[(group, "seed")]
                t["up_one"] += n > wins[(group, "one")]
                t["down_one"] += n < wins[(group, "one")]

    def track(self, row: Result) -> None:
        """Test whether extra exact hits were already available without recursion."""
        for label in ("initial", "one", "two", "more"):
            self.depth[label] += getattr(row.offer, label)
        for method in ("seed", "one", "two"):
            self.depth["differ_" + method] += row.offer.changed("last", method)
            if "last" in row.hits and method not in row.hits:
                self.depth["gain_" + method] += 1
                if not ({"triple", "ordinal"} & row.hits):
                    self.depth["beyond_" + method] += 1
                if not ({"triple", "ordinal", "forward", "backward"} & row.hits):
                    self.depth["exclusive_" + method] += 1

    def publish(self, work: Path) -> None:
        """Report the depth distribution and the paired denominators separately."""
        with (work / "rounds.tsv").open("w", encoding="ascii") as file:
            for step, n in sorted(self.steps.items()):
                print("steps", step, n, sep="\t", file=file)
            for key, n in sorted(self.depth.items()):
                print(
                    "origins"
                    if key in {"initial", "one", "two", "more"}
                    else "questions",
                    key,
                    n,
                    sep="\t",
                    file=file,
                )
        fields = tuple(self.totals[("all", "seed")])
        with (work / "scores.tsv").open("w", encoding="ascii") as file:
            print("sample", "method", *fields, sep="\t", file=file)
            for (case, method), counts in sorted(self.totals.items()):
                print(case, method, *(counts[k] for k in fields), sep="\t", file=file)


def run(split: str, scope: str) -> None:
    """Read the full output and the independently located later spellings."""
    work = base(split, scope)
    answers = records(work)
    counts = Counts()
    for source in pages(split, scope):
        counts.page(panel(source, answers, scope), source)
    if next(answers, None):
        raise ValueError("Unassigned answers")
    counts.publish(work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scope", choices=SCOPE, default="full")
    args = parser.parse_args()
    run(args.split, args.scope)
