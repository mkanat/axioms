"""Find a missing spelling, then give the completed multiset to the order reader."""

from __future__ import annotations

import argparse
import subprocess
from itertools import batched
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.order.delete.prepare import DIRECTORY
from ai.training.descriptions.order.prepare import WORK, observed
from ai.training.descriptions.order.write import compile_writer, data, teaching

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.order.prepare import Order

STUDIES = ("dev", "dev-full", "test")
METHODS = (
    "literal",
    "presence",
    "inside",
    "position",
    "mirror",
    "unsigned",
    "start",
    "one",
    "free",
    "generic",
    "backoff",
    "weighted",
    "generic_mirror",
    "generic_unsigned",
    "pooled",
    "combined",
    "exchange",
)
type Evidence = tuple[int, int, int, int]


class Decision(NamedTuple):
    """One selected Mass and the counts supporting it. Empty means pass."""

    word: str
    evidence: Evidence
    ties: int


def decision(word: str, field: str) -> Decision:
    """Keep the number of ties before alphabetical resolution."""
    a, b, c, d, n = map(int, field.split(","))
    if (
        min(a, b, c, d, n) < 0
        or bool(n) != bool(word)
        or bool(word) != any((a, b, c, d))
    ):
        raise ValueError("Malformed decision counts")
    return Decision(word, (a, b, c, d), n)


class Proposal(NamedTuple):
    """The request and proposed words without any label, order or missing index."""

    known: Order
    paragraph: str
    observations: int
    alternatives: int
    licensed: tuple[int, ...]
    choices: dict[str, Decision]

    def sorted_bag(self, word: str) -> str:
        """Expose the new Mass in exactly the same way as any other one."""
        return " ".join(sorted((*self.known, word)))

    def request(self, word: str) -> str:
        """Recover first and last positions from the visible paragraph only."""
        if not word:
            raise ValueError("No spelling supplied")
        return observed(-1, self.paragraph, self.sorted_bag(word)).line(hidden=True)


def read(study: str, folder: Path) -> Iterator[Proposal]:
    """Join the input and proposed words in the same order."""
    split = data(study)
    with (
        (folder / f"{split}.asks").open(encoding="utf-8") as requests,
        (folder / f"{study}.proposed").open(encoding="utf-8") as choices,
    ):
        required = ["articles", "fillings", "licensed"]
        for name in METHODS:
            required.extend([name, f"{name}_evidence"])
        if next(choices).split() != required:
            raise ValueError("Wrong decision table")
        for question, line in zip(requests, choices, strict=True):
            have, paragraph = question.rstrip("\n").split("\t")
            size, count, observed_at, *fields = line.rstrip("\n").split("\t")
            active = tuple(map(int, observed_at.split(","))) if observed_at else ()
            selections = {
                method: decision(*pair)
                for method, pair in zip(METHODS, batched(fields, 2), strict=True)
            }
            yield Proposal(
                tuple(have.split()),
                paragraph,
                int(size),
                int(count),
                active,
                selections,
            )


def compile_proposer(folder: Path) -> Path:
    """Build only the first, missing-Mass decision."""
    executable = folder / "propose"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_name("propose.cpp"),
            "-o",
            executable,
        ],
        check=True,
    )
    return executable


def propose(study: str, folder: Path, sources: list[Path], program: Path) -> None:
    """No reference file or table of later ordering decisions is required."""
    with TemporaryDirectory(dir=folder) as tmp:
        output = Path(tmp) / f"{study}.proposed"
        subprocess.run(
            [program, folder / f"{data(study)}.asks", output, *sources], check=True
        )
        output.replace(folder / output.name)


def project(study: str, folder: Path, stage: Path) -> int:
    """Ask identical questions only once, with no indication which Mass was inferred."""
    previous: dict[str, int] = {}
    with (
        (stage / f"{study}.orders").open("w", encoding="utf-8") as out,
        (stage / f"{study}.pointers").open("w", encoding="utf-8") as links,
    ):
        for item in read(study, folder):
            current = {"": 0}
            for result in item.choices.values():
                word = result.word
                if word in current:
                    continue
                if all(w == word for w in item.known):
                    current[word] = -1
                    continue
                entry = item.request(word)
                if entry not in previous:
                    previous[entry] = len(previous) + 1
                    out.write(entry)
                current[word] = previous[entry]
            print(
                *(current[x.word] for x in item.choices.values()), sep="\t", file=links
            )
    return len(previous)


def complete(study: str, folder: Path, sources: list[Path], program: Path) -> None:
    """Order the proposed bags using exactly the earlier frozen reader."""
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        n = project(study, folder, stage)
        print(study, n, "distinct ordering questions", flush=True)
        subprocess.run(
            [
                program,
                stage / f"{study}.orders",
                stage / f"{study}.ordered",
                "-",
                *sources,
            ],
            check=True,
        )
        for path in stage.iterdir():
            path.replace(folder / path.name)


def run(study: str, stage: str) -> None:
    """Use the teaching rows for this study for both decisions."""
    if study not in STUDIES:
        raise ValueError("Unknown experiment")
    sources = teaching(study, WORK)
    with TemporaryDirectory(dir=DIRECTORY) as tmp:
        build = Path(tmp)
        if stage in {"both", "propose"}:
            propose(study, DIRECTORY, sources, compile_proposer(build))
        if stage in {"both", "complete"}:
            complete(study, DIRECTORY, sources, compile_writer(build))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    parser.add_argument(
        "--stage", choices=("propose", "complete", "both"), default="both"
    )
    settings = parser.parse_args()
    run(settings.study, settings.stage)
