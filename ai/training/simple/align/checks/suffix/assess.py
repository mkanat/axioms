"""Check four independent alignment searches and compare answers on identical questions."""

from __future__ import annotations

import argparse
import csv
import shutil
import struct
from dataclasses import astuple, dataclass, fields
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align import ledger, prepare, score
from ai.training.simple.align.checks.counterpart import SCORES
from ai.training.simple.align.checks.spelling import SIDES
from ai.training.simple.align.checks.suffix.project import manifest
from ai.training.simple.align.checks.verify import DATA, check_seals, save

if TYPE_CHECKING:
    from pathlib import Path

type Key = tuple[str, str, str, str, str]
type Panel = dict[prepare.Name, tuple[str, ...]]
type Grades = dict[Key, dict[str, str]]
METHODS = ("places", "bag")
COLUMNS = (
    "n",
    "links",
    "admitted",
    "proposed",
    "ties",
    "correct",
    "split_credit",
    "unique",
    "unique_correct",
    "mutual",
    "mutual_correct",
    "strict",
    "strict_correct",
)


class View(NamedTuple):
    """One of the four projections, including its on-disk name."""

    name: str
    folder: Path
    mask: str


def sequence(base: Path, alternative: Path) -> tuple[View, ...]:
    """Order the interventions from fewest to most words omitted."""
    return (
        View("visible", base, "visible"),
        View("suffix", alternative, "visible"),
        View("lower", alternative, "hidden"),
        View("hidden", base, "hidden"),
    )


def measurements(views: tuple[View, ...]) -> Grades:
    """Reproduce a small subset of the direct report for both control projections."""
    result = {}
    for v in views:
        with (v.folder / "report.tsv").open(encoding="utf-8") as table:
            for r in csv.DictReader(table, delimiter="\t"):
                if (
                    r["method"] in METHODS
                    and r["group"] in {"all", "separate"}
                    and r["projection"] == v.mask
                ):
                    key = (v.name, r["cohort"], r["from"], r["method"], r["group"])
                    if key in result:
                        raise ValueError("Duplicate report row")
                    result[key] = r
    return result


@dataclass(slots=True)
class Change:
    """Counts for one fixed set of questions before and after a restriction."""

    n: int = 0
    different: int = 0
    before_correct: int = 0
    after_correct: int = 0
    gains: int = 0
    losses: int = 0
    before_admitted: int = 0
    after_admitted: int = 0
    routes_opened: int = 0
    routes_closed: int = 0

    def add(
        self, choices: tuple[int, int], correct: int, admissions: tuple[bool, bool]
    ) -> None:
        """Keep each transition paired, including changes involving abstention."""
        a, b = choices
        left, right = admissions
        self.n += 1
        self.different += a != b
        self.before_correct += a == correct
        self.after_correct += b == correct
        self.gains += a != correct and b == correct
        self.losses += a == correct and b != correct
        self.before_admitted += left
        self.after_admitted += right
        self.routes_opened += not left and right
        self.routes_closed += left and not right

    def check(self, before: dict[str, str], after: dict[str, str]) -> None:
        """Check groups against the unchanged grading code."""
        old = self.n, self.before_correct, self.before_admitted
        new = self.n, self.after_correct, self.after_admitted
        for r, expected in ((before, old), (after, new)):
            if tuple(int(r[k]) for k in ("n", "correct", "admitted")) != expected:
                raise ValueError("Unpaired comparison")


class Choices:
    """Read a sealed comparison after scoring."""

    def __init__(self, view: View) -> None:
        """Only the main and shared-word comparisons are used here."""
        self.book = ledger.Book(view.folder, view.mask)
        self.ranks = (view.folder / "key" / f"{view.mask}.truth").read_bytes()

    def admitted(self, j: int) -> bool:
        """Require both comparisons to assign positive scores to every proposal."""
        places, bag = struct.unpack_from("<II", self.ranks, SCORES.size * j)
        if bool(places) != bool(bag):
            raise ValueError("Different proposal sets")
        return bool(places)

    def answer(self, side: str, q: int, k: int) -> int:
        """Recover a chosen row or the abstention marker."""
        return ledger.request(self.book.votes[side], q, k).row


class Comparison:
    """Count effects of a particular mask change on corresponding paragraphs."""

    def __init__(self, folder: Path, pair: tuple[View, View], stage: int) -> None:
        """Load one transition at a time, leaving all row positions unchanged."""
        self.before = Choices(pair[0])
        self.after = Choices(pair[1])
        if self.before.book.names != self.after.book.names:
            raise ValueError("Row orders differ")
        self.stage = stage
        self.removed = {s: (folder / "changes" / s).read_bytes() for s in SIDES}
        self.rows: dict[tuple[str, str, str, str], Change] = {}

    def changed(self, side: str, index: int) -> bool:
        """Check the deleted-word count at this transition for one masked paragraph."""
        return bool(self.removed[side][3 * index + self.stage])

    def collect(self, indices: tuple[int, int], panels: Panel) -> None:
        """Add both directions from the same linked pair."""
        i, j = indices
        name = self.before.book.names["simple"][j]
        if name not in panels:
            return
        if self.before.book.names["en"][i] != name:
            raise ValueError("Missing correspondence")
        admissions = self.before.admitted(j), self.after.admitted(j)
        shared = ["all"]
        if "separate" in panels[name]:
            shared.append("separate")
        for side, other, q, r in (("simple", "en", j, i), ("en", "simple", i, j)):
            change = self.changed(side, q) + 2 * self.changed(other, r)
            exposure = ("neither", "question", "counterpart", "both")[change]
            for k, method in enumerate(METHODS):
                answers = self.before.answer(side, q, k), self.after.answer(side, q, k)
                for group in [*shared, exposure] if k == 0 else shared:
                    key = name.cohort, side, method, group
                    self.rows.setdefault(key, Change()).add(answers, r, admissions)


def transitions(
    folder: Path,
    views: tuple[View, ...],
    panels: Panel,
    answers: list[int],
    grades: Grades,
) -> dict[Key, Change]:
    """Check paired differences and their total against each graded view."""
    result = {}
    for stage, pair in enumerate(pairwise(views)):
        comparison = Comparison(folder, pair, stage)
        for j, i in enumerate(answers):
            comparison.collect((i, j), panels)
        for base, entry in comparison.rows.items():
            if base[-1] in {"all", "separate"}:
                entry.check(
                    grades[(pair[0].name, *base)], grades[(pair[1].name, *base)]
                )
            result[(f"{pair[0].name}_to_{pair[1].name}", *base)] = entry
        del comparison
    return result


def assess(part: str, data: Path = DATA) -> dict[Key, Change]:
    """Read labels only after verifying that all decisions were published."""
    base = data / "align" / part
    alt = base.parent / "checks" / "suffix" / part
    if part not in prepare.PARTS or tuple(ledger.METHODS[:2]) != METHODS:
        raise ValueError("Unsupported input")
    check_seals(base)
    if manifest(alt) != (alt / "sealed.sha256").read_text(encoding="ascii"):
        raise ValueError("Altered observations or predictions")
    (alt / "key").mkdir(exist_ok=True)
    for side in SIDES:
        shutil.copyfile(base / "key" / side, alt / "key" / side)
    answers = score.pairs(alt)
    score.truth(alt, answers)
    panels = score.inputs(part, data)
    score.summarize(alt, part, answers, panels)
    views = sequence(base, alt)
    grades = measurements(views)
    changes = transitions(alt, views, panels, answers, grades)
    common = ("cohort", "from", "method", "group")
    save(
        alt / "layers.tsv",
        [
            ("view", *common, *COLUMNS),
            *((*key, *(r[c] for c in COLUMNS)) for key, r in sorted(grades.items())),
        ],
    )
    save(
        alt / "effects.tsv",
        [
            ("transition", *common, *(f.name for f in fields(Change))),
            *((*key, *astuple(r)) for key, r in sorted(changes.items())),
        ],
    )
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS)
    assess(parser.parse_args().part)
