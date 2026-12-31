"""Find all literal continuations through the first disputed column."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.live.rollout.width.run import FOLDER as OLD
from ai.training.prose.opening.interior.live.rollout.width.run import read
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import mapped
from ai.training.prose.opening.run import compile_cpp

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.live.rollout.width.run import TrialRow
    from ai.training.prose.opening.ledger import Tokens

HERE = Path(__file__).parent
FOLDER = OLD / "witnesses"
RECORD = Struct("<17I")


class Counts(NamedTuple):
    """Pairs of counts from all surviving sites and the subset of outside sites."""

    n: int
    outside: int
    keep: int
    different: int
    complete: int
    other_complete: int
    alternate: int
    other_alternate: int

    def decisions(self) -> dict[str, bool]:
        """Each rule selects stay or ask using only the existing counts."""
        return {
            "outside": bool(self.different),
            "any": bool(self.keep),
            "retained_only": bool(self.keep and not self.different),
            "none": not self.keep,
            "majority": 2 * self.different > self.outside,
            "full_outside": bool(self.other_complete),
        }


def direct(
    words: Tokens, k: int, other_word: int, sites: list[tuple[Tokens, bool]]
) -> Counts:
    """Reduce each group after reading complete six-position training continuations."""
    if not 0 < k < 6:
        return Counts(0, 0, 0, 0, 0, 0, 0, 0)
    branch = [(v, outside) for v, outside in sites if v[:k] == words[:k]]
    chosen = [v for v in branch if v[0][k] == words[k]]
    exact = [v for v in branch if v[0] == words]
    alternate = [v for v in branch if v[0][k] == other_word]
    return Counts(
        *(
            n
            for group in (branch, chosen, exact, alternate)
            for n in (len(group), sum(other for _, other in group))
        )
    )


def records(split: str) -> Iterator[tuple[TrialRow, Counts, Counts]]:
    """Match both decisions to their earlier visible openings."""
    data = RECORD.iter_unpack(mapped(FOLDER / f"{split}.table"))
    for q, r in zip(read(OLD / f"{split}.table"), data, strict=True):
        if q.number != r[0]:
            raise ValueError("Opening changed")
        yield q, Counts(*r[1:9]), Counts(*r[9:])


def run(split: str) -> None:
    """Write a binary ledger, without reading the actual unobserved continuations."""
    source, opening, _ = directories("full")
    FOLDER.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=FOLDER) as name:
        tmp = Path(name)
        exe = compile_cpp(HERE / "all.cpp", tmp)
        src = OLD / f"{split}.table"
        dest = tmp / src.name
        subprocess.run([exe, source, split, opening, src, dest], check=True)
        dest.replace(FOLDER / dest.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
