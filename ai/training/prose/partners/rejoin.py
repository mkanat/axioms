"""Fix a starting vote and compare letting a previous training row participate again."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.partners.agreement import source
from ai.training.prose.partners.records import panels, rules

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.records import Panel

SOURCE = Path(__file__).with_suffix(".cpp")
SIX = Struct("<6I")
HEADER = Struct("<10I")
POPULATIONS = ("across", "agreement")
VARIANTS = (
    "original",
    "one",
    "two",
    "joint",
    "shift",
    "column",
    "strict",
    "bridge",
    "late",
    "last",
    "early",
)
ANSWER = Struct("<7I")
KEY = Struct("<2I")


class Proposal(NamedTuple):
    """The continuation and the number of active steps or available bridges."""

    words: Words
    active: int


def replies(path: Path) -> Iterator[tuple[int, str, dict[str, Proposal]]]:
    """Parse the writer's answers without the evaluation paragraph."""
    with path.open("rb") as stream:
        while raw := stream.read(KEY.size):
            cut, arm = KEY.unpack(raw)
            proposals: dict[str, Proposal] = {}
            for name in VARIANTS:
                row = ANSWER.unpack(stream.read(ANSWER.size))
                proposals[name] = Proposal(row[:6], row[6])
            yield cut, POPULATIONS[arm], proposals


def arms(p: Panel) -> Iterator[tuple[str, str]]:
    """Name the original donor ballots and keep the first choice unchanged."""
    if p.one.width != 1:
        return
    if p.votes["across"].size:
        yield "across", "across"
    stage = source(p)
    if p.choice(stage)[0] != p.choice("one")[0]:
        yield "agreement", stage


def pack(work: Path, split: str, path: Path) -> None:
    """Write the donor sequences, starting decision and origin for each opening."""
    bits = {rule: 1 << i for i, rule in enumerate(rules(work))}
    with path.open("wb") as output:
        for p in panels(work, split):
            for arm, name in arms(p):
                count = p.votes[name].size
                output.write(
                    HEADER.pack(
                        p.number, POPULATIONS.index(arm), p.x, count, *p.choice(name)
                    )
                )
                voters = [
                    d.words
                    for d, flags in zip(p.donors, p.members, strict=True)
                    if flags & bits[name]
                ]
                if len(voters) != count:
                    raise ValueError("Inconsistent donor count")
                for w in voters:
                    output.write(SIX.pack(*w))


def run(base: Path, split: str) -> None:
    """Run the comparison using only the prior votes and training text."""
    work = base / "prose" / "partners"
    with tempfile.TemporaryDirectory(dir=work) as where:
        exe = Path(where) / "rejoin"
        prompts = Path(where) / "panels"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                SOURCE,
                "-o",
                exe,
            ],
            check=True,
        )
        pack(work, split, prompts)
        subprocess.run([exe, base, prompts, work / f"{split}.rejoin"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
