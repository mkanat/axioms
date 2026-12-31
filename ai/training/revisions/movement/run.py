"""Keep observing changes, proposing them from old text, and judging them separate."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.revisions.movement.data import COHORTS, SOURCE, WORK, build, extract
from ai.training.revisions.movement.frames import catalog
from ai.training.revisions.movement.score import measure
from ai.training.revisions.movement.write import Writer, decide, locations


@dataclass(frozen=True, slots=True)
class Experiment:
    """File locations for an ordinary or an internal development run."""

    cohort: str
    split: str = "dev"
    pilot: bool = False

    @property
    def directory(self) -> Path:
        """Keep the internal rehearsal separate from the shared sources."""
        return WORK / ("pilot" if self.pilot else "full") / self.cohort

    def paired(self, split: str) -> Path:
        """Locate one collection of matched paragraphs."""
        return (
            self.directory / f"{split}.tsv"
            if self.pilot
            else SOURCE / f"{split}.{self.cohort}.tsv"
        )

    @property
    def input(self) -> Path:
        """Address only visible rows, never the scoring text."""
        return self.directory / f"{self.split}.old"

    @property
    def movements(self) -> Path:
        """Training changes found by the observer."""
        return self.directory / "train.mov"

    @property
    def ledger(self) -> Path:
        """The writer records decisions here before consulting the newer version."""
        return self.directory / f"{self.split}.ledger"

    def cut_pilot(self) -> None:
        """Subdivide only development, keeping whole pages together."""
        if not self.pilot or self.split != "dev":
            raise ValueError("Use development only for the pilot")
        source = SOURCE / f"dev.{self.cohort}.tsv"
        self.directory.mkdir(parents=True, exist_ok=True)
        with (
            source.open("rb") as f,
            self.paired("train").open("wb") as learn,
            self.paired("dev").open("wb") as check,
        ):
            for line in f:
                page = line.partition(b"\t")[0]
                n = int.from_bytes(sha256(b"movement/" + page).digest())
                (learn if n % 5 else check).write(line)

    def expose(self) -> None:
        """Publish tokenized earlier paragraphs without metadata or the later paragraph."""
        self.directory.mkdir(parents=True, exist_ok=True)
        with (
            self.paired(self.split).open("rb") as f,
            self.input.open("wb") as old,
        ):
            for line in f:
                fields = line.split(b"\t")
                if len(fields) != 6:
                    raise ValueError("Expected two paragraphs")
                old.write(fields[4] + b"\n")


def prepare(trial: Experiment) -> None:
    """Count observable crossings on the training partition."""
    trial.directory.mkdir(parents=True, exist_ok=True)
    source = trial.paired("train")
    movements = trial.movements
    extract(source, movements, trial.directory)
    rules = movements.with_suffix(".rules")
    catalog(movements, rules)
    catalog(movements.with_suffix(".whole"), movements.with_suffix(".proof"))
    matcher = build(trial.directory, "align")
    locations(matcher, rules, source, movements.with_suffix(".sites"), training=True)


def issue(trial: Experiment) -> None:
    """Generate every proposal without destination files or scores."""
    matcher = build(trial.directory, "align")
    with TemporaryDirectory(dir=trial.directory) as tmp:
        matches = Path(tmp) / "matches"
        ledger = Path(tmp) / "ledger"
        locations(
            matcher,
            trial.movements.with_suffix(".rules"),
            trial.input,
            matches,
            training=False,
        )
        writer = Writer(trial.movements)
        decide(writer, trial.input, matches, ledger)
        ledger.replace(trial.ledger)


def main() -> None:
    """Run each independent step for one of the two corpus comparisons."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "step", choices=("train", "expose", "issue", "measure", "pilot")
    )
    parser.add_argument("cohort", choices=COHORTS)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    a = parser.parse_args()
    trial = Experiment(a.cohort, a.split, a.step == "pilot")
    if trial.pilot:
        trial.cut_pilot()
    if a.step in {"train", "pilot"}:
        prepare(trial)
    if a.step in {"expose", "pilot"}:
        trial.expose()
    if a.step in {"issue", "pilot"}:
        issue(trial)
    if a.step in {"measure", "pilot"}:
        measure(trial)


if __name__ == "__main__":
    main()
