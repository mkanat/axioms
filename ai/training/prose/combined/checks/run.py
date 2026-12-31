"""Independently replay, compare, and characterize the combined prose answers."""

from __future__ import annotations

import argparse
import filecmp
import hashlib
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.checks.report import write

HERE = Path(__file__).parent
DATA = Path("tmp/symbols")
STEPS = ("replay", "score", "proposals", "flanks", "report")


@dataclass(frozen=True, slots=True)
class Trial:
    """Locate one shared experiment and keep all audit output separate."""

    split: str
    pilot: bool = False
    base: Path = DATA

    def __post_init__(self) -> None:
        """Allow only development on the small inputs."""
        if self.split not in {"dev", "test"} or (self.pilot and self.split == "test"):
            raise ValueError("Use dev or full test")

    @property
    def home(self) -> Path:
        """Find the text tables for this run."""
        return self.base / "prose" / "pilot" if self.pilot else self.base

    @property
    def work(self) -> Path:
        """Find a private output directory outside the source tree."""
        return (
            self.base
            / "prose"
            / "combined"
            / "checks"
            / ("pilot" if self.pilot else self.split)
        )

    @property
    def inputs(self) -> Path:
        """Use the position data for this partition."""
        return self.home / "prose" / self.split

    def compare(self) -> None:
        """Check every reply including the set of accepted departures from One."""
        for name in ("next", "six"):
            official = self.home / "prose" / "combined" / f"{self.split}.{name}"
            reconstructed = self.work / f"replay.{name}"
            if not filecmp.cmp(official, reconstructed, shallow=False):
                raise ValueError(f"Different official {name} decisions")
            print(name, "byte-for-byte agreement", flush=True)

    def seal(self) -> None:
        """Save hashes of reconstructed interventions and alternatives before scoring."""
        with (self.work / "replay.sha256").open("w", encoding="ascii") as f:
            for name in (
                "replay.next",
                "replay.six",
                "runner.next",
                "runner.six",
                "routes",
            ):
                path = self.work / name
                with path.open("rb") as source:
                    digest = hashlib.file_digest(source, "sha256").hexdigest()
                print(digest, "", path, file=f)

    def program(self, key: str) -> None:
        """Run one independent stage and publish its log on completion."""
        with TemporaryDirectory(dir=self.work) as temp:
            task = Path(temp)
            executable = task / "audit"
            build(HERE / f"{key}.cpp", executable)
            with (task / f"{key}.log").open("w", encoding="ascii") as log:
                subprocess.run(
                    [
                        executable,
                        self.base,
                        self.split,
                        "pilot" if self.pilot else "full",
                        self.work,
                    ],
                    check=True,
                    stdout=log,
                )
            log_path = self.work / f"{key}.log"
            (task / log_path.name).replace(log_path)
            print(log_path.read_text(encoding="ascii").rstrip(), flush=True)


def build(source: Path, dest: Path) -> None:
    """Compile without linking the primary writer or its scoring programs."""
    subprocess.run(
        ["g++", "-Wall", "-Wextra", "-Werror", "-std=c++20", "-O3", source, "-o", dest],
        check=True,
    )


def run(trial: Trial, selected: tuple[str, ...]) -> None:
    """Require identical sparse ledgers before opening answer-side checks."""
    trial.work.mkdir(parents=True, exist_ok=True)
    for name in selected:
        start = time.monotonic()
        if name == "score":
            trial.compare()
        if name == "report":
            write(trial)
        else:
            trial.program(name)
        if name == "replay":
            trial.seal()
        print(f"{name} in {time.monotonic() - start:.2f} s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--step", choices=STEPS, action="append")
    a = parser.parse_args()
    run(Trial(a.split, a.pilot), tuple(a.step or STEPS))
