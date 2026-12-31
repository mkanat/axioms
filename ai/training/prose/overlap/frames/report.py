"""Contrast genuine and exchanged central words as the shared Collection grows."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.frames.run import SITES, frames
from ai.training.prose.overlap.pairs.audit import read

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.frames.run import Frame
    from ai.training.prose.overlap.pairs.audit import Answer


class Scores(NamedTuple):
    """Count witnessed placements for both assignments on one or both sides."""

    original: Answer
    other: Answer

    def combined(self, right: Scores) -> Scores:
        """Pool a left and a right comparison of the same alternatives."""
        return Scores(
            tuple(a + b for a, b in zip(self.original, right.original, strict=True)),
            tuple(a + b for a, b in zip(self.other, right.other, strict=True)),
        )


def score(group: tuple[Answer, ...], k: int) -> Scores:
    """Read the two presentations and the two exchanges on the same side."""

    def observations(a: Answer, b: Answer) -> Answer:
        same_distance = bool(a[0] or a[6]) + bool(b[0] or b[6])
        reversed_sign = bool(a[6]) + bool(b[6])
        return (
            same_distance,
            reversed_sign,
            *(bool(a[j]) + bool(b[j]) for j in range(k + 1)),
        )

    a, b, c, d = group
    return Scores(observations(a, b), observations(c, d))


class Trial(NamedTuple):
    """The whole frame, a fixed span and the two directional comparisons."""

    frame: Frame
    distance: int
    left: Scores
    right: Scores


def trials(work: Path) -> Iterator[Trial]:
    """Align the two sides and assignments with each structural record."""
    tables = batched(read(SITES, work / "sites"), 4)
    for frame in frames(work):
        for d in frame.spans():
            yield Trial(
                frame, d, score(next(tables), frame.k), score(next(tables), frame.k)
            )
    if next(tables, None) is not None:
        raise ValueError("Extra witness records")


class Tests:
    """Read alphabetic positions and, after writing, exact local frame exposure."""

    def __init__(self, root: Path, split: str, *, literal: bool) -> None:
        """Keep local training exposure outside the assignment process."""
        path = root / "prose"
        self.letters = (path / split / "letters").read_bytes()
        self.text = numbers(path / split / "text")
        self.widths = (
            numbers(path / "literal" / (split + ".one"))[::8] if literal else None
        )

    def attested(self, f: Frame) -> bool:
        """Test whether both central sequences, length 2k+1, appeared in training."""
        if self.widths is None:
            return False
        length = 2 * f.k + 1
        return (
            self.widths[f.a - f.row_a - 2 + f.k] >= length
            and self.widths[f.b - f.row_b - 2 + f.k] >= length
        )

    def lexical(self, f: Frame, d: int) -> bool:
        """Require alphabetic Masses at every tested and surrounding position."""
        offsets = (-d, d, *range(-f.k, f.k + 1))
        return all(self.letters[self.text[p + i]] for p in (f.a, f.b) for i in offsets)

    def panels(self, trial: Trial) -> Iterator[tuple[str, Scores]]:
        """Show the matched controls along with every broad assignment."""
        f, d, left, right = trial
        both = left.combined(right)
        yield "all", both
        yield "left", left
        yield "right", right
        if f.sparse:
            yield "sparse", both
        labels = [""]
        if self.lexical(f, d):
            labels.append("lexical_")
            yield "lexical", both
            yield "lexical_left", left
            yield "lexical_right", right
            if self.attested(f):
                labels.append("supported_")
                yield "supported", both
        for i, name in ((2, "pairs"), (3, "triples")):
            if both.original[i] == both.other[i] == 4:
                for prefix in labels:
                    yield prefix + name, both


class Count:
    """Retain exact wins, ties and losses for every depth."""

    def __init__(self) -> None:
        """Allow up to five attached positions plus the three endpoint controls."""
        self.n = 0
        self.wins = [0] * 8
        self.losses = [0] * 8

    def add(self, scores: Scores) -> None:
        """Compare the available witnesses, giving one point to each position."""
        self.n += 1
        for i, (a, b) in enumerate(zip(*scores, strict=True)):
            self.wins[i] += a > b
            self.losses[i] += a < b

    def output(self, k: int, d: int, name: str) -> None:
        """Print assignment outcomes in their recorded order."""
        print(
            k,
            d,
            name,
            self.n,
            *(
                f"{self.wins[j]}/{self.n - self.wins[j] - self.losses[j]}/{self.losses[j]}"
                for j in range(k + 3)
            ),
        )


def report(root: Path, split: str, *, literal: bool) -> None:
    """Keep all span and depth conditions separate."""
    work = root / "prose" / "overlap" / "frames" / split
    panels = Tests(root, split, literal=literal)
    data: dict[tuple[int, int, str], Count] = defaultdict(Count)
    for trial in trials(work):
        for name, scores in panels.panels(trial):
            data[(trial.frame.k, trial.distance, name)].add(scores)
    print("k span panel pairs either reversed depths_0_through_k")
    for (k, d, name), count in sorted(data.items()):
        count.output(k, d, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--literal", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    report(base, args.split, literal=args.literal)
