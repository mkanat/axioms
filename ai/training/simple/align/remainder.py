"""Repeat the same alignment after removing unique reciprocal pairs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import compare, ledger, prepare, score, sequence

type Ballots = dict[str, memoryview[int]]
type Mask = dict[str, bytearray]
type Results = defaultdict[tuple[str, str, str, str, int], Step]


def issue(folder: Path, program: Path) -> None:
    """Save both removal treatments before reading any pair labels."""
    out = folder / "remainder"
    out.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=folder) as d:
        temp = Path(d)
        subprocess.run([program, folder, temp], check=True)
        with (temp / "results.sha256").open("w", encoding="utf-8") as f:
            for path in sorted(temp.iterdir()):
                if path.name == "results.sha256":
                    continue
                with path.open("rb") as source:
                    code = hashlib.file_digest(source, "sha256").hexdigest()
                print(code, out / path.name, sep="  ", file=f)
        for path in temp.iterdir():
            path.replace(out / path.name)


def fresh(n: int) -> Mask:
    """Use a separate bitmap per edition."""
    return {s: bytearray(n) for s in prepare.LANGS}


def verify(votes: Ballots, removed: Mask, stride: int) -> Mask:
    """Reconstruct every new reciprocal match, ensuring endpoints remain available."""
    n = len(removed["en"])
    extra = fresh(n)
    for lang, other in (("en", "simple"), ("simple", "en")):
        ballot = votes[lang]
        if len(ballot) != stride * n:
            raise ValueError("Wrong ballot size")
        for j in range(n):
            target = ballot[j * stride + 1]
            if target != ledger.MISSING and (
                removed[lang][j] or removed[other][target]
            ):
                raise ValueError("Choice uses a removed endpoint")
    for i, j in sequence.mutual(votes["en"], votes["simple"], stride, 0):
        extra["en"][i] = extra["simple"][j] = 1
    return extra


@dataclass(slots=True)
class Step:
    """Track newly made decisions and previous errors that rule out recovery."""

    n: int = 0
    direct: int = 0
    active: int = 0
    missing: int = 0
    attempted: int = 0
    ties: int = 0
    added: int = 0
    hit: int = 0
    strict: int = 0
    strict_hit: int = 0
    missing_assignment: int = 0
    never_proposed: int = 0
    gain: int = 0
    loss: int = 0
    reserved: int = 0
    correct: int = 0
    after: int = 0

    def extend(self, last: Step) -> None:
        """Apply all gains and losses to the last round's running total."""
        if self.active != self.n - last.reserved:
            raise ValueError("Active denominator mismatch")
        self.reserved = last.reserved + self.added
        self.correct = last.correct + self.hit
        self.after = last.after + self.gain - self.loss


def count(
    tally: Step,
    choice: ledger.Decision,
    old: ledger.Decision,
    answer: int,
    state: tuple[bool, bool, bool],
) -> None:
    """Separate surviving questions by the availability of the right counterpart."""
    present, reserved, admitted = state
    tally.active += 1
    tally.missing += not present
    tally.attempted += choice.rank > 0
    tally.ties += choice.ties > 1
    if reserved:
        success = choice.row == answer
        strict = choice.rank >> 24 >= 2
        tally.added += 1
        tally.hit += success
        tally.strict += strict
        tally.strict_hit += strict and success
        tally.missing_assignment += not present
        tally.never_proposed += success and not admitted
        tally.gain += success and old.row != answer
        tally.loss += not success and old.row == answer


class Study:
    """Read the current answers and original unconstrained votes exactly once."""

    def __init__(self, folder: Path, part: str, mode: str) -> None:
        """Attach prior admission and cohort identities after sealing the choices."""
        self.folder = folder
        self.mode = mode
        self.book = ledger.Book(folder, mode)
        self.truth = compare.little(folder / "key" / f"{mode}.truth")
        labels = self.book.names["simple"]
        self.n = len(labels)
        self.active = [
            (q.cohort, j, i)
            for j, i in enumerate(score.pairs(folder))
            if (q := labels[j]).part == part
        ]
        self.totals: Results = defaultdict(Step)

    def step(self, treatment: str, k: int, removed: Mask) -> Mask:
        """Check all winners against earlier removals in this treatment."""
        if k == 1:
            votes = self.book.votes
            stride = ledger.FIELDS
        else:
            prefix = f"{self.mode}.{treatment}.{k}."
            votes = {
                s: compare.little(self.folder / "remainder" / (prefix + s))
                for s in prepare.LANGS
            }
            stride = 4
        fresh_votes = verify(votes, removed, stride)
        for cohort, j, i in self.active:
            admitted = bool(self.truth[j * len(ledger.METHODS)])
            for lang, other, q, r in (("en", "simple", i, j), ("simple", "en", j, i)):
                item = self.totals[(self.mode, cohort, lang, treatment, k)]
                item.n += 1
                old = ledger.request(self.book.votes[lang], q, 0)
                item.direct += old.row == r
                if removed[lang][q]:
                    continue
                outcome = ledger.Decision(*votes[lang][q * stride : q * stride + 3])
                state = (not removed[other][r], bool(fresh_votes[lang][q]), admitted)
                count(item, outcome, old, r, state)
        for lang in prepare.LANGS:
            for j, x in enumerate(fresh_votes[lang]):
                if x:
                    removed[lang][j] = 1
        return removed

    def run(self) -> None:
        """Recreate the fixed first stage for both arms of the comparison."""
        for treatment in ("frozen", "recount"):
            removed = fresh(self.n)
            for k in (1, 2, 3):
                removed = self.step(treatment, k, removed)
                for (mode, cohort, lang, method, at), item in self.totals.items():
                    if method != treatment or at != k:
                        continue
                    prior = (
                        Step(after=item.direct)
                        if k == 1
                        else self.totals[(mode, cohort, lang, treatment, k - 1)]
                    )
                    item.extend(prior)
                    if treatment == "frozen" and item.never_proposed:
                        raise ValueError("New proposal under frozen frequencies")


def grade(part: str, work: Path = prepare.WORK) -> None:
    """Complete the two trajectories using the same original answer lists."""
    folder = work / part
    compare.check(folder, "remainder")
    with (folder / "remainder.tsv").open("w", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            ["projection", "cohort", "from", "policy", "round", *asdict(Step())]
        )
        for mode in sequence.MODES:
            study = Study(folder, part, mode)
            study.run()
            for key, item in sorted(study.totals.items()):
                writer.writerow([*key, *asdict(item).values()])


def run(part: str, work: Path = prepare.WORK) -> None:
    """Remove, recheck both directions, then publish all outcomes."""
    issue(work / part, prepare.compile_program("remainder", work))
    grade(part, work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS[1:])
    run(parser.parse_args().part)
