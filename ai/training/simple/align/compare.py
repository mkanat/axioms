"""Compare realigned and original nominations after both complete ledgers exist."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align.exchange import TRIALS
from ai.training.simple.align.ledger import (
    FIELDS,
    METHODS,
    MISSING,
    Book,
    Decision,
    request,
)
from ai.training.simple.align.prepare import HIDDEN, LANGS, MASS, PARTS, WORK
from ai.training.simple.align.score import pairs

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def check(folder: Path, stage: str = "transfer") -> None:
    """Verify every stored decision before opening the scoring key."""
    with (folder / stage / "results.sha256").open(encoding="utf-8") as f:
        for row in f:
            digest, name = row.strip().split("  ", 1)
            path = folder / stage / name.rsplit("/", 1)[-1]
            with path.open("rb") as source:
                if hashlib.file_digest(source, "sha256").hexdigest() != digest:
                    raise ValueError(f"Different predictions in {path}")


def little(path: Path) -> memoryview[int]:
    """Read the recorded unsigned integers."""
    return memoryview(path.read_bytes()).cast("I")


def prompts(folder: Path) -> Iterator[memoryview[int]]:
    """Keep a separate view of each Simple opening."""
    data = little(folder / "public" / "simple")
    i = 0
    while i < len(data):
        k = i + 1 + data[i]
        yield data[i + 1 : k]
        i = k
    if i != len(data):
        raise ValueError("Invalid row length")


def result(data: memoryview[int], i: int) -> Decision:
    """Read the one-method records."""
    return Decision(*data[3 * i : 3 * i + 3])


class Plan(NamedTuple):
    """A candidate and flags for eligibility and acceptance."""

    answer: Decision
    mutual: bool


def idea(trial: dict[str, memoryview[int]], language: str, j: int) -> Plan:
    """Check whether the new unpaired search proposes the same link in reverse."""
    other = "en" if language == "simple" else "simple"
    d = result(trial[language], j)
    reciprocal = False
    if d.ties == 1:
        back = result(trial[other], d.row)
        reciprocal = back.ties == 1 and back.row == j
    return Plan(d, reciprocal)


@dataclass(slots=True)
class Stats:
    """Report coverage, positive and negative answers and their sources."""

    n: int = 0
    before: int = 0
    after: int = 0
    attempted: int = 0
    changed: int = 0
    gain: int = 0
    loss: int = 0
    ties: int = 0
    mutual: int = 0
    mutual_hit: int = 0
    gain_omitted: int = 0
    gain_available: int = 0
    gain_unambiguous: int = 0
    loss_unambiguous: int = 0
    gain_on_changed_row: int = 0
    loss_on_changed_row: int = 0
    gain_if_open: int = 0
    loss_if_open: int = 0
    gain_mutual: int = 0
    loss_mutual: int = 0

    def add(
        self, base: Plan, new: Plan, target: int, *, admitted: bool, changed: bool
    ) -> None:
        """Keep all direct comparisons paired, including a single abstention."""
        old = base.answer.row == target
        after = new.answer.row == target
        self.n += 1
        self.before += old
        self.after += after
        self.attempted += new.answer.row != MISSING
        self.changed += base.answer.row != new.answer.row
        self.ties += new.answer.ties > 1
        self.mutual += new.mutual
        self.mutual_hit += new.mutual and after
        decisive = base.answer.ties <= 1 and new.answer.ties <= 1
        if old and not after:
            self.loss += 1
            self.loss_unambiguous += decisive
            self.loss_on_changed_row += changed
            self.loss_if_open += not base.mutual
            self.loss_mutual += not base.mutual and new.mutual
        if after and not old:
            self.gain += 1
            self.gain_omitted += not admitted
            self.gain_available += admitted
            self.gain_unambiguous += decisive
            self.gain_on_changed_row += changed
            self.gain_if_open += not base.mutual
            self.gain_mutual += not base.mutual and new.mutual


class Comparison:
    """Keep only one projection's primary observations in memory."""

    def __init__(
        self, folder: Path, part: str, projection: str, stage: str = "transfer"
    ) -> None:
        """Obtain the original selections and blinded page numbers."""
        self.folder = folder
        self.results = folder / stage
        self.part = part
        self.projection = projection
        self.book = Book(folder, projection)
        self.truth = little(folder / "key" / f"{projection}.truth")
        self.key = pairs(folder)
        self.input = {
            i: r
            for i, r in enumerate(prompts(folder))
            if self.book.names["simple"][i].part == part
        }
        self.summary: defaultdict[tuple[str, str, str], Stats] = defaultdict(Stats)

    def observed(self, rule: str) -> dict[str, memoryview[int]]:
        """Ensure the identity control exactly reproduces first-round decisions."""
        data = {
            s: little(self.results / f"{self.projection}.{rule}.{s}") for s in LANGS
        }
        for lang, votes in data.items():
            n = len(self.book.names[lang])
            if len(votes) != 3 * n:
                raise ValueError("Incomplete transfer ledger")
            if rule == "original":
                for j in range(3):
                    if self.book.votes[lang][j::FIELDS] != votes[j::3]:
                        raise ValueError("Identity control failed")
        return data

    def compare(self, rule: str, table: str | None = None) -> None:
        """Count interventions with and without a changed true Simple opening."""
        data = self.observed(rule)
        destination = self.results / f"changes.{self.projection}.{rule}.tsv"
        with (self.folder / "maps" / (table or rule)).open(encoding="ascii") as f:
            changed = {
                int(line.split()[1]) for line in f if line.split()[0] != line.split()[1]
            }
        with destination.open("w", encoding="utf-8") as out:
            for j, row in self.input.items():
                i = self.key[j]
                group = self.book.names["simple"][j]
                applies = any(
                    (self.projection == "visible" or w & HIDDEN)
                    and w % (MASS) in changed
                    for w in row
                )
                for lang, q, answer in (("simple", j, i), ("en", i, j)):
                    was = request(self.book.votes[lang], q, 0)
                    prior = Plan(was, bool(self.book.nomination(q, lang, 0).mutual))
                    after = idea(data, lang, q)
                    self.summary[(group.cohort, lang, rule)].add(
                        prior,
                        after,
                        answer,
                        admitted=bool(self.truth[j * len(METHODS)]),
                        changed=applies,
                    )
                    if (was.row == answer) != (after.answer.row == answer):
                        print(
                            group.cohort,
                            group.row,
                            lang,
                            was.row,
                            after.answer.row,
                            answer,
                            was.ties,
                            after.answer.ties,
                            int(applies),
                            sep="\t",
                            file=out,
                        )


def run(
    part: str,
    work: Path = WORK,
    stage: str = "transfer",
    options: dict[str, str] | None = None,
) -> None:
    """Load the records after all methods have been published."""
    folder = work / part
    check(folder, stage)
    if options is None:
        options = {rule: rule for rule in TRIALS}
    with (folder / f"{stage}.tsv").open("w", encoding="utf-8") as file:
        w = csv.writer(file, delimiter="\t", lineterminator="\n")
        w.writerow(["projection", "cohort", "from", "rule", *asdict(Stats())])
        for projection in ("hidden", "visible"):
            counts = Comparison(folder, part, projection, stage)
            for method, table in options.items():
                counts.compare(method, table)
            for key, row in sorted(counts.summary.items()):
                if (
                    row.after - row.before != row.gain - row.loss
                    or row.gain != row.gain_available + row.gain_omitted
                ):
                    raise ValueError("Bad paired totals")
                w.writerow([projection, *key, *asdict(row).values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS[1:])
    run(parser.parse_args().part)
