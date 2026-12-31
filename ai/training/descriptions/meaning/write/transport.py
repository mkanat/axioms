"""Test both ends of every moved position, including its hypothesized origin."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.lineage.history import read_history
from ai.training.descriptions.meaning.prepare import DATA
from ai.training.descriptions.meaning.write.effects import Relationship, observations
from ai.training.descriptions.meaning.write.input import output, source
from ai.training.descriptions.meaning.write.score import lines, release, text_table

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.lineage.history import Details, History
    from ai.training.descriptions.meaning.write.effects import Trial
    from ai.training.descriptions.meaning.write.score import Release, Table, Words


def at(i: int, width: int, delta: int) -> int:
    """Get the location at a signed distance from the nearest interval end."""
    if not delta:
        raise ValueError("No zero displacements")
    return (i if delta < 0 else i + width - 1) + delta


class Move(NamedTuple):
    """One actual intervention in the unseen suffix of a complete reply."""

    trial: Trial
    role: Relationship
    current: Words
    j: int

    @property
    def i(self) -> int:
        """Origin of X in the source paragraph."""
        return int(self.trial.row["i"])

    @property
    def q(self) -> int:
        """Origin of Y in the proposed description."""
        return int(self.trial.row["q"])

    @property
    def new(self) -> str:
        """The word transported from the supplied paragraph."""
        return self.trial.proposed[self.j - self.trial.cut]

    @property
    def dx(self) -> int:
        """Signed distance in the source paragraph from X."""
        return int(self.trial.row["marks"].split()[self.j])

    @property
    def dy(self) -> int:
        """Signed distance in the proposed description from Y."""
        if self.q <= self.j < self.q + len(self.role.y):
            raise ValueError("Overlap")
        return self.j - (self.q if self.j < self.q else self.q + len(self.role.y) - 1)

    def reverse(self) -> str | None:
        """Try a different word at the same distance on the opposite side of X."""
        now = at(self.i, len(self.role.x), self.dx)
        if not (0 <= now < len(self.current) and self.current[now] == self.new):
            raise ValueError("Movement has no source witness")
        opposite = at(self.i, len(self.role.x), -self.dx)
        if 0 <= opposite < len(self.current):
            word = self.current[opposite]
            if word.isalpha() and word != self.new:
                return word
        return None

    def scores(self) -> Counter[str]:
        """Count matched controls only where both sides are available."""
        c: Counter[str] = Counter()
        actual = self.trial.full
        present = self.role.y == actual[self.q : self.q + len(self.role.y)]
        wanted = actual[self.j] if self.j < len(actual) else None
        fixed = self.trial.fixed[self.j - self.trial.cut]
        correct = wanted == self.new
        copied = fixed == wanted
        c["moves"] += 1
        c["correct"] += correct
        c["copied"] += copied
        c["origin"] += present
        c["together"] += present and correct
        c["origin_copy"] += present and copied
        opposite = self.reverse()
        if opposite is not None:
            c["mirror_x"] += 1
            c["mirror_actual"] += correct
            c["mirror_opposite"] += wanted == opposite
            c["mirror_copy"] += copied
            c["mirror_origin"] += present
            c["mirror_together"] += present and correct
            c["mirror_reverse"] += present and wanted == opposite
            c["mirror_original"] += present and copied
        other = at(self.q, len(self.role.y), -self.dy)
        if present and self.j < len(actual) and self.trial.cut <= other < len(actual):
            c["mirror_y"] += 1
            c["target_actual"] += correct
            c["target_opposite"] += actual[other] == self.new
        return c

    def groups(self, h: History, *, novel: bool) -> Iterator[str]:
        """Separate earlier arrangements from other placements in the new rows."""
        yield "all"
        if self.q >= self.trial.cut:
            yield "future"
        elif self.q + len(self.role.y) <= self.trial.cut:
            yield "visible"
        else:
            yield "partial"
        if h.strict:
            yield "strict"
        if self.role.longer:
            yield "longer"
        seen, preferred = h.observed(self.dx, self.dy)
        if seen:
            yield "prior"
            if preferred:
                yield "preferred"
        elif abs(self.dx) <= 4 and abs(self.dy) == 1:
            yield "new_in_extent"
        else:
            yield "out_of_extent"
        if self.trial.cut == self.j:
            yield "next"
        if int(self.trial.row["new"]) & (1 << self.j):
            yield "unknown"
        if novel:
            yield "novel"
        yield f"source_{self.dx:+d}"
        yield "same_side" if self.dx * self.dy > 0 else "opposite_sides"


class Study(NamedTuple):
    """Read the current prose in prompt order, keeping only one row in memory."""

    reference: Release
    history: Details
    paragraphs: Path

    def moves(self, folder: Path, mode: str) -> Iterator[Move]:
        """Join each case to its paragraph without reordering."""
        prose = enumerate(lines(self.paragraphs))
        page, current = next(prose)
        for row in observations(self.reference, folder, mode):
            number = int(row.row["page"])
            while page < number:
                page, current = next(prose)
            if page != number:
                raise ValueError("Unordered trace")
            for site in row.moved():
                yield Move(row, Relationship.from_trace(row.row), current, site)

    def analyze(self, root: Path, mode: str) -> None:
        """Report token decisions independently of movement-free replies."""
        rows: Table = []
        for group in ("answers", "cross"):
            folder = root / group
            if not folder.is_dir():
                continue
            counts: dict[str, Counter[str]] = defaultdict(Counter)
            for test in self.moves(folder, mode):
                scores = test.scores()
                for label in test.groups(
                    self.history[test.trial.key],
                    novel=test.trial.full not in self.reference.seen,
                ):
                    counts[label].update(scores)
            for key, c in sorted(counts.items()):
                rows.append(
                    {
                        "group": group,
                        "scope": key,
                        **{
                            k: c[k]
                            for k in (
                                "moves",
                                "correct",
                                "copied",
                                "origin",
                                "together",
                                "origin_copy",
                                "mirror_x",
                                "mirror_actual",
                                "mirror_opposite",
                                "mirror_copy",
                                "mirror_origin",
                                "mirror_together",
                                "mirror_reverse",
                                "mirror_original",
                                "mirror_y",
                                "target_actual",
                                "target_opposite",
                            )
                        },
                    }
                )
        text_table(root / "transport.tsv", rows)


def main() -> None:
    """Check the released answers, the recorded origin and the surrounding sites."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--mode", nargs="+", choices=("blank", "prefix"), default=("blank", "prefix")
    )
    parser.add_argument("--ratio", type=int, nargs="+", default=(128,))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    study = Study(
        release(args.split, pilot=args.pilot),
        read_history(source(pilot=args.pilot)),
        DATA / (args.split + ".first.txt"),
    )
    for mode in args.mode:
        for ratio in args.ratio:
            study.analyze(
                output(pilot=args.pilot) / (args.split + "." + mode) / str(ratio), mode
            )


if __name__ == "__main__":
    main()
