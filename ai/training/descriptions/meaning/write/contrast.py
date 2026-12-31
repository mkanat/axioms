"""Compare signed placements with other positions and other matched articles."""

from __future__ import annotations

import argparse
from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from math import fsum
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.lineage.history import read_history
from ai.training.descriptions.meaning.prepare import DATA
from ai.training.descriptions.meaning.write.input import output, source
from ai.training.descriptions.meaning.write.score import lines, release, text_table
from ai.training.descriptions.meaning.write.transport import Study, at

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.write.effects import Pair
    from ai.training.descriptions.meaning.write.score import Row, Table, Words
    from ai.training.descriptions.meaning.write.transport import Move


class Case(NamedTuple):
    """An actual attempted move on a whole-description prompt."""

    pair: Pair
    dx: int
    dy: int
    word: str
    needed: str
    origin_right: bool
    elsewhere_right: bool
    frame: Words
    novel: bool
    unknown: bool

    @classmethod
    def prepare(cls, move: Move, study: Study) -> Case:
        """Mark what could be fixed by replacing only the one disputed word."""
        obj = move.trial
        if obj.cut:
            raise ValueError("Whole descriptions only")

        def rest(words: Words) -> Words:
            return (*words[: move.j], "", *words[move.j + 1 :])

        missing = move.j >= len(obj.full)
        origin = obj.full[move.q : move.q + len(move.role.y)] == move.role.y
        frame = rest(obj.proposed)
        return cls(
            obj.key,
            move.dx,
            move.dy,
            move.new,
            "" if missing else obj.full[move.j],
            origin,
            not missing and rest(obj.full) == frame,
            frame,
            obj.full not in study.reference.seen,
            bool(int(obj.row["new"]) & (1 << move.j)),
        )

    def groups(self) -> Iterator[str]:
        """Subsets concern the word, the origin and the entire description."""
        yield "all"
        if self.origin_right:
            yield "origin"
        if self.novel:
            yield "novel"
        if self.unknown:
            yield "unknown"


def frequencies(bank: Path, target: Path) -> dict[str, int]:
    """Use only earlier articles A, B and C to match commonness."""
    requested = {word for row in lines(target) for word in row}
    counts = array("I")
    counts.frombytes((bank / "prose_uses").read_bytes())
    with (bank / "words").open(encoding="utf-8") as f:
        result = {}
        for row, n in zip(f, counts, strict=True):
            word = row.rstrip("\n")
            if word in requested:
                result[word] = n
    return result


def neighboring(move: Move, earlier: dict[str, int]) -> dict[str, Counter[str]]:
    """Collect alphabetic positions within eight places of the same X."""
    options: dict[str, Counter[str]] = defaultdict(Counter)
    n = earlier.get(move.new, 0)
    for direction in (-1, 1):
        for extent in range(1, 9):
            dx = extent * direction
            i = at(move.i, len(move.role.x), dx)
            if not 0 <= i < len(move.current):
                break
            word = move.current[i]
            if not word.isalpha() or word == move.new:
                continue
            m = earlier.get(word, 0)
            same_side = move.dx * direction > 0
            matched = max(m, n) <= 2 * min(m, n)
            options["nearby"][word] += 1
            if same_side:
                options["same_side"][word] += 1
            if matched:
                options["similar_frequency"][word] += 1
                if same_side:
                    options["similar_frequency_same_side"][word] += 1
    return options


@dataclass
class Count:
    """Sum successful words and the exact conditional shares among alternatives."""

    n: int = 0
    actual: int = 0
    whole: int = 0
    chances: Counter[int] = field(default_factory=Counter)
    full: Counter[int] = field(default_factory=Counter)

    def add(self, case: Case, n: int, right: int) -> None:
        """Include cases with at least one genuinely different substitution."""
        if not n:
            return
        if not 0 <= right <= n:
            raise ValueError("Impossible alternative count")
        self.n += 1
        self.actual += case.word == case.needed
        self.whole += case.elsewhere_right and case.word == case.needed
        self.chances[n] += right
        self.full[n] += right if case.elsewhere_right else 0

    def result(self) -> Row:
        """Only the two counterfactual expectations are non-integer."""

        def expected(counts: Counter[int]) -> str:
            return f"{fsum(v / n for n, v in counts.items()):.6f}"

        return {
            "cases": self.n,
            "correct": self.actual,
            "expected": expected(self.chances),
            "whole": self.whole,
            "expected_whole": expected(self.full),
        }


@dataclass
class Swaps:
    """Every article at the same ordered positions supplies at most one option."""

    cases: list[Case] = field(default_factory=list)
    words: Counter[str] = field(default_factory=Counter)

    def add(self, item: Case) -> None:
        """Remember the actual proposed Mass, irrespective of success."""
        self.cases.append(item)
        self.words[item.word] += 1

    def compare(self) -> Iterator[tuple[Case, int, int]]:
        """Exclude opportunities that keep the same word."""
        for c in self.cases:
            options = len(self.cases) - self.words[c.word]
            right = self.words[c.needed] if c.word != c.needed else 0
            if options:
                yield c, options, right


type Change = tuple[tuple[str, str], int, int]
type Pool = dict[tuple[str, str], Count]


def register(tally: Pool, name: str, case: Case, options: int, correct: int) -> None:
    """Give each placement in each scope equal weight, whatever its option count."""
    for label in case.groups():
        tally[(name, label)].add(case, options, correct)


def intervention(study: Study, folder: Path, uses: dict[str, int]) -> Table:
    """Match both X and Y identities and both signed distances across articles."""
    tally: Pool = defaultdict(Count)
    same: dict[Change, Swaps] = defaultdict(Swaps)
    text: dict[tuple[Change, Words], Swaps] = defaultdict(Swaps)
    for change in study.moves(folder, "blank"):
        item = Case.prepare(change, study)
        key = item.pair, item.dx, item.dy
        same[key].add(item)
        text[(key, item.frame)].add(item)
        for name, options in neighboring(change, uses).items():
            register(tally, name, item, options.total(), options[item.needed])
    for name, buckets in (
        ("other_page", same.values()),
        ("other_page_same_text", text.values()),
    ):
        for block in buckets:
            for entry, n, hits in block.compare():
                register(tally, name, entry, n, hits)
    return [
        {"group": folder.name, "intervention": name, "scope": scope, **c.result()}
        for (name, scope), c in sorted(tally.items())
    ]


def main() -> None:
    """Apply the same controls before reading results from either writer."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--ratio", nargs="+", type=int, default=[128])
    args = parser.parse_args()
    bank = source(pilot=args.pilot)
    study = Study(
        release(args.split, pilot=args.pilot),
        read_history(bank),
        DATA / (args.split + ".first.txt"),
    )
    uses = frequencies(bank, study.paragraphs)
    for ratio in args.ratio:
        root = output(pilot=args.pilot) / (args.split + ".blank") / str(ratio)
        rows = []
        for name in ("answers", "cross"):
            if (root / name).is_dir():
                rows.extend(intervention(study, root / name, uses))
        text_table(root / "contrast.tsv", rows)


if __name__ == "__main__":
    main()
