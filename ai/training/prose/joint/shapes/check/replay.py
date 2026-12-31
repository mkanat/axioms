"""Audit all pilot shape decisions against the original paragraph text."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.shapes.check.cells import (
    METHODS,
    choose,
    count,
    prepare,
    project,
)
from ai.training.prose.joint.shapes.check.openings import SILENT, Index, read, turns

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.joint.shapes.check.cells import Counts, Matrix
    from ai.training.prose.joint.shapes.check.openings import Turn, Words

BASE = Path("tmp/symbols/prose")
PILOT = BASE / "pilot" / "links"
OUTPUT = BASE / "joint" / "shapes" / "pilot"
COLUMNS = (*METHODS, "short", "three")
FRAME = Struct("<8I")
OPTION = Struct("<2I")
EVIDENCE = Struct("<30I15Q")
CHOICES = Struct("<17I")


def check(expected: Words, actual: Words, name: str, request: int) -> None:
    """Locate the first disagreement before attempting to tally results."""
    if actual != expected:
        raise ValueError(f"Request {request} {name}: expected {expected}, saw {actual}")


class Archive:
    """Visit recorded frames, choices, candidate positions and all evidence cells."""

    def __init__(self, folder: Path) -> None:
        """Instantiate a pilot reader with no shared training index."""
        self.frames = (folder / "frames").read_bytes()
        self.options = (folder / "options").read_bytes()
        self.evidence = (folder / "evidence").read_bytes()
        self.choices = (folder / "choices").read_bytes()
        self.frame = self.start = self.ends = 0

    def verify(self, t: Turn, counts: list[Counts], decisions: Words) -> None:
        """Compare one record and all its alternatives in request order."""
        pos = t.request
        options = t.opening.options
        check(
            (pos, self.start, len(options), *t.visible),
            FRAME.unpack_from(self.frames, self.frame * FRAME.size),
            "frame",
            pos,
        )
        check(
            decisions,
            CHOICES.unpack_from(self.choices, self.frame * CHOICES.size),
            "rank",
            pos,
        )
        for option, e in zip(options, counts, strict=True):
            n = self.start
            check(
                option, OPTION.unpack_from(self.options, n * OPTION.size), "option", pos
            )
            check(
                e.flatten(),
                EVIDENCE.unpack_from(self.evidence, n * EVIDENCE.size),
                "counts",
                pos,
            )
            self.ends += option.mass == 0
            self.start += 1
        self.frame += 1

    def finish(self) -> None:
        """Reject any unexamined rows or extra bytes."""
        if (
            self.frame * FRAME.size != len(self.frames)
            or self.start * OPTION.size != len(self.options)
            or self.start * EVIDENCE.size != len(self.evidence)
            or self.frame * CHOICES.size != len(self.choices)
        ):
            raise ValueError("Unexpected extra data")


@dataclass
class Comparison:
    """Count gains and losses as separate events with independent page totals."""

    n: int = 0
    possible: int = 0
    before: int = 0
    after: int = 0
    changed: int = 0
    gains: int = 0
    losses: int = 0
    deltas: Counter[int] = field(default_factory=Counter)

    def add(
        self, article: int, truth: int, base: int, trial: int, *, available: bool
    ) -> None:
        """Credit exactly the original next word or End."""
        self.n += 1
        self.possible += available
        self.changed += base != trial
        self.before += base == truth
        self.after += trial == truth
        delta = int(trial == truth) - int(base == truth)
        self.deltas[article] += delta
        self.gains += delta > 0
        self.losses += delta < 0

    def row(self) -> Words:
        """Keep zero as an extreme when no page moved in that direction."""
        deltas = list(self.deltas.values())
        return (
            len(deltas),
            self.n,
            self.possible,
            self.before,
            self.after,
            self.changed,
            self.gains,
            self.losses,
            sum(x > 0 for x in deltas),
            sum(x < 0 for x in deltas),
            max([0, *deltas]),
            min([0, *deltas]),
        )


class Report:
    """Group the recomputed ballots and compare the complete table."""

    def __init__(self, letters: set[int]) -> None:
        """Start with no article marked as previously seen."""
        self.letters = letters
        self.seen: set[int] = set()
        self.results: dict[tuple[str, str], Comparison] = defaultdict(Comparison)

    def subsets(
        self, t: Turn, cells: list[Counts], *, available: bool
    ) -> Iterator[str]:
        """Select the same conditions without any recorded filter flags."""
        yield "all"
        if not cells:
            return
        lexical = all(x in self.letters for x in t.visible) and all(
            x.mass in self.letters for x in t.opening.options
        )
        yield "ties"
        yield "ties_vs_singles"
        yield "ties_vs_short"
        yield f"w{t.opening.width}"
        if t.clear:
            yield "clear"
        if t.article not in self.seen:
            self.seen.add(t.article)
            yield "first_on_page"
        if lexical:
            yield "lexical"
        if available:
            yield "answer_among_ties"
        if len(cells) == 2:
            yield "two"
        if t.opening.votes > 1:
            yield "multiple_sites"
        saturated = all(all(c.joint) for c in cells)
        if saturated:
            yield "saturated"
        if all(all(c.singles) and c.joint[0] for c in cells):
            yield "pairs_and_adjacent"
            if t.clear:
                yield "pairs_and_adjacent_clear"
            if lexical:
                yield "pairs_and_adjacent_lexical"
            if not saturated:
                yield "unresolved_pairs"

    def score(self, t: Turn, cells: list[Counts], selected: Words) -> None:
        """Preserve One on every cut outside the chosen tie group."""
        if cells:
            options = [a.mass for a in t.opening.options]
            available = t.truth in options
            votes = [options[i] for i in selected]
        else:
            available = t.opening.one == t.truth
            votes = [t.opening.one] * len(METHODS)
        votes.extend((t.opening.short, t.opening.three))
        answers = dict(zip(COLUMNS, votes, strict=True))
        for group in self.subsets(t, cells, available=available):
            base = (
                answers[group.removeprefix("ties_vs_")]
                if group.startswith("ties_vs_")
                else t.opening.one
            )
            for method, trial in answers.items():
                self.results[(group, method)].add(
                    t.article, t.truth, base, trial, available=available
                )

    def verify(self, path: Path) -> None:
        """Check all fields and reject duplicate or missing comparisons."""
        expected = set(self.results)
        with path.open(encoding="utf-8") as f:
            rows = csv.reader(f, delimiter="\t")
            if next(rows) != [
                "group",
                "method",
                "pages",
                "n",
                "possible",
                "base",
                "correct",
                "changed",
                "gain",
                "loss",
                "pages_up",
                "pages_down",
                "max_page",
                "min_page",
            ]:
                raise ValueError("Unexpected report schema")
            for group, method, *values in rows:
                key = (group, method)
                expected.remove(key)
                check(
                    self.results[key].row(),
                    tuple(map(int, values)),
                    f"{group}/{method}",
                    -1,
                )
        if expected:
            raise ValueError(f"Missing comparisons {sorted(expected)}")


def controls(prompts: list[Turn], text: list[int]) -> None:
    """Cross-check every original first choice and paragraph exposure flag."""
    saved = PILOT.parent / "prose"
    literal = saved / "literal"
    one = Struct("<8I").iter_unpack((literal / "dev.one").read_bytes())
    three = Struct("<8I").iter_unpack((literal / "dev.three").read_bytes())
    short = Struct("<6I").iter_unpack((literal / "dev.ties").read_bytes())
    overlap = memoryview((saved / "overlap" / "dev.rows").read_bytes()).cast("I")

    def mass(p: int) -> int:
        return text[p + 1] if p else SILENT

    row = 0
    for t, a, b, c in zip(prompts, one, three, short, strict=True):
        x = t.opening
        check(
            (x.width, x.votes, x.one, x.three, x.short, int(t.clear)),
            (
                a[0],
                a[6],
                mass(a[5]),
                mass(b[5]),
                mass(c[1]),
                int(not any(overlap[row : row + 2])),
            ),
            "literal controls",
            t.request,
        )
        if x.options:
            check((x.options[0].witness,), (a[5],), "first site", t.request)
        if not t.truth:
            row += 2
    if row != len(overlap):
        raise ValueError("Unexpected overlap file length")


def rebuild() -> tuple[list[Turn], Matrix, Counter[int], set[int]]:
    """Use the two case-preserved paragraph files and their article IDs."""
    ids = {"": 0}
    training = read(PILOT, "train", ids)
    target = read(PILOT, "dev", ids)
    index = Index(training, target)
    prompts = turns(index, target)
    controls(prompts, index.text)
    del index
    table = prepare((t.visible, c.mass) for t in prompts for c in t.opening.options)
    count((row for _, row in training), table)
    frequency = Counter(w for _, row in training for w in row)
    frequency[0] = len(training)
    return prompts, table, frequency, {i for word, i in ids.items() if word.isalpha()}


def replay() -> None:
    """Recompute every first choice before checking any outcomes."""
    prompts, table, frequency, letters = rebuild()
    log = Archive(OUTPUT)
    report = Report(letters)
    for turn in prompts:
        counts = [project(table, turn.visible, c.mass) for c in turn.opening.options]
        decisions: Words = ()
        if counts:
            decisions = choose(
                counts, tuple(frequency[c.mass] for c in turn.opening.options)
            )
            log.verify(turn, counts, decisions)
        report.score(turn, counts, decisions)
    log.finish()
    report.verify(OUTPUT / "report")
    print(
        len(prompts),
        "openings",
        log.frame,
        "ties",
        log.start,
        "options",
        log.ends,
        "End options",
    )
    print(
        len(table),
        "keys",
        log.start * 45,
        "counts",
        log.frame * len(METHODS),
        "decisions",
    )
    print(len(report.results), "report rows verified")


if __name__ == "__main__":
    replay()
