"""Reserve every earlier reciprocal winner at both endpoints before accepting new pairs."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING

from ai.training.simple.align import addition, compare, exchange, ledger, prepare, score

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def reverse(lang: str) -> str:
    """Reverse the roles of source and candidate."""
    return "simple" if lang == "en" else "en"


@dataclass(slots=True)
class Change:
    """All new links, conflicts and net improvements for one direction."""

    n: int = 0
    original: int = 0
    old_mutual: int = 0
    old_mutual_hit: int = 0
    proposed: int = 0
    paired: int = 0
    paired_hit: int = 0
    gain: int = 0
    loss: int = 0
    accepted: int = 0
    accepted_hit: int = 0
    replacements: int = 0
    corrected: int = 0
    broken: int = 0

    def add(
        self, original: compare.Plan, new: compare.Plan, answer: int, *, taken: bool
    ) -> None:
        """Evaluate both unilateral and bilateral policies on the same question."""
        old = original.answer.row == answer
        right = new.answer.row == answer
        self.n += 1
        self.original += old
        self.old_mutual += original.mutual
        self.old_mutual_hit += original.mutual and old
        self.proposed += new.mutual
        if original.mutual or not new.mutual:
            return
        self.paired += 1
        self.paired_hit += right
        self.gain += right and not old
        self.loss += old and not right
        if taken:
            return
        self.accepted += 1
        self.accepted_hit += right
        self.replacements += original.answer.row != new.answer.row
        self.corrected += right and not old
        self.broken += old and not right


def plan(book: ledger.Book, lang: str, q: int, k: int) -> compare.Plan:
    """Recover the unique reverse choice directly from the existing ballots."""
    d = ledger.request(book.votes[lang], q, k)
    if d.ties != 1:
        return compare.Plan(d, mutual=False)
    back = ledger.request(book.votes[reverse(lang)], d.row, k)
    return compare.Plan(d, back.ties == 1 and back.row == q)


type Trial = tuple[str, str, int, dict[str, memoryview[int]]]


def trials(folder: Path, mode: str) -> Iterator[Trial]:
    """Each alternative tests against exactly the same original winners."""
    empty: dict[str, memoryview[int]] = {}
    for k, rule in enumerate(ledger.METHODS):
        yield "literal", rule, k, empty
    for stage, rules in (
        ("transfer", exchange.TRIALS),
        ("addition", tuple(addition.RULES)),
    ):
        for rule in rules:
            if rule != "original":
                votes = {
                    s: compare.little(folder / stage / f"{mode}.{rule}.{s}")
                    for s in prepare.LANGS
                }
                yield stage, rule, 0, votes


type Results = defaultdict[tuple[str, str, str, str, str], Change]


def evaluate(folder: Path, part: str, mode: str, totals: Results) -> None:
    """Check reciprocal alternatives before reading whether a change was correct."""
    book = ledger.Book(folder, mode)
    answer = score.pairs(folder)
    queries = [
        (p.cohort, j, answer[j])
        for j, p in enumerate(book.names["simple"])
        if p.part == part
    ]
    for stage, rule, k, source in trials(folder, mode):
        for cohort, j, i in queries:
            for lang, q, r in (("simple", j, i), ("en", i, j)):
                candidate = (
                    plan(book, lang, q, k)
                    if not source
                    else compare.idea(source, lang, q)
                )
                original = plan(book, lang, q, 0)
                occupied = (
                    candidate.mutual
                    and plan(book, reverse(lang), candidate.answer.row, 0).mutual
                )
                totals[(mode, cohort, lang, stage, rule)].add(
                    original, candidate, r, taken=occupied
                )


def verify(folder: Path, totals: Results) -> None:
    """Reproduce both directions of the earlier single-question score changes."""
    for stage in ("addition", "transfer"):
        with (folder / f"{stage}.tsv").open(encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                if row["rule"] == "original":
                    continue
                key = row["projection"], row["cohort"], row["from"], stage, row["rule"]
                result = totals[key]
                if (result.gain, result.loss, result.original) != (
                    int(row["gain_mutual"]),
                    int(row["loss_mutual"]),
                    int(row["before"]),
                ):
                    raise ValueError("Unilateral changes differ from original ledger")


def run(part: str, work: Path = prepare.WORK) -> None:
    """Make simultaneous decisions without allowing one endpoint two matches."""
    folder = work / part
    for stage in ("addition", "transfer"):
        compare.check(folder, stage)
    totals: Results = defaultdict(Change)
    for mode in ("visible", "hidden"):
        evaluate(folder, part, mode, totals)
    verify(folder, totals)
    with (folder / "reciprocal.tsv").open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["projection", "cohort", "from", "stage", "rule", *asdict(Change())])
        for label, result in sorted(totals.items()):
            w.writerow([*label, *asdict(result).values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS[1:])
    run(parser.parse_args().part)
