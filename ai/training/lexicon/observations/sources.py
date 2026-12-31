"""Check open choices against direct partners and frequency controls."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.derive import METHODS
from ai.training.lexicon.observations.labels import different, rows
from ai.training.lexicon.observations.tally import Tally, show

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.observations.labels import Labels


@dataclass
class Sources:
    """Keep the nominated choices for each target together, ties included."""

    tally: Tally = field(default_factory=Tally)
    targets: int = 0
    proposals: int = 0
    hits: int = 0

    def score(self, labels: Labels, x: str, choices: list[list[str]]) -> None:
        """Average over sources for that target, then over independent controls."""
        if not choices or not choices[0]:
            raise ValueError("Missing target sources")
        self.targets += len(choices)
        for option in choices:
            if len(set(option)) != len(option) or x in option:
                raise ValueError("Control repeats a word")
            self.proposals += len(option)
            marks = [labels.marks(x, y) for y in option]
            self.hits += any(m.synonym for m in marks)
            for m in marks:
                self.tally.add(m, len(marks) * len(choices))


class Candidate(NamedTuple):
    """Record the five original replacements of one nominated source."""

    word: str
    mutual: bool
    controls: list[str]


def ranked(labels: Labels) -> None:
    """Use actual ranked sets and the fixed five nearest-exposure controls."""
    all_rows: defaultdict[tuple[str, str], list[Candidate]] = defaultdict(list)
    for mode, x, y, m, *other in rows("ranked"):
        if len(other) != 5:
            raise ValueError("Expected five controls")
        all_rows[(mode, x)].append(Candidate(y, m == "1", other))
    scores: defaultdict[tuple[str, str, str], Sources] = defaultdict(Sources)
    for (mode, x), links in all_rows.items():
        for subset in ("all", "mutual", "oneway"):
            pool = [
                row
                for row in links
                if subset == "all" or (subset == "mutual") == row.mutual
            ]
            if not pool:
                continue
            choices = [[row.word for row in pool]]
            controls = [[r.controls[i] for r in pool] for i in range(5)]
            scores[(mode, subset, "selected")].score(labels, x, choices)
            scores[(mode, subset, "control")].score(labels, x, controls)
    Tally.header("rule", "sample", "choice", "proposals", "any_synonym")
    for (mode, subset, kind), group in scores.items():
        trials = 5 if kind == "control" else 1
        if group.targets / trials != group.tally.value(0):
            raise ValueError("Unequal target weights")
        group.tally.report(
            mode, subset, kind, group.proposals // trials, show(group.hits / trials)
        )


def changes(labels: Labels) -> None:
    """Count matched gains and losses of at least one explicit synonym."""
    anchors: defaultdict[str, set[str]] = defaultdict(set)
    hit: defaultdict[str, set[str]] = defaultdict(set)
    for mode, x, y, *_ in rows("ranked"):
        anchors[mode].add(x)
        if labels.synonyms(x, y):
            hit[mode].add(x)
    print("first", "second", "targets", "both", "first_only", "second_only", sep="\t")
    # A target without a positive shared frame has no source and no support.
    targets = set.union(*anchors.values())
    if len(targets) != 3884:
        raise ValueError("Different target inventory")
    for a, b in combinations(METHODS, 2):
        print(
            a,
            b,
            len(targets),
            len(hit[a] & hit[b]),
            len(hit[a] - hit[b]),
            len(hit[b] - hit[a]),
            sep="\t",
        )


class Selection(NamedTuple):
    """A mutual first choice in one half of the utterances."""

    first: str
    partner: str
    band: int
    other: list[str]


def eligible(x: str, y: str, part: str) -> bool:
    """Require the same screen for the proposed and comparison words."""
    if part == "all":
        return True
    good = min(len(x), len(y)) >= 3 and x.isalpha() and y.isalpha()
    return good and (part == "alpha" or different(x, y))


def suggestions(
    data: list[Selection], part: str
) -> Iterator[tuple[str, str, list[str]]]:
    """Give each target equal weight across alternative admissible partner choices."""
    kept = [c for c in data if eligible(c.first, c.partner, part)]
    bands: defaultdict[int, list[str]] = defaultdict(list)
    for c in kept:
        bands[c.band].append(c.partner)
    for x, y, band, other in kept:
        yield "selected", x, [y]
        runner = [w for w in other if eligible(x, w, part)]
        if runner:
            yield "with_runner", x, [y]
            yield "runner", x, runner
        swapped = [w for w in bands[band] if w not in {x, y} and eligible(x, w, part)]
        if swapped:
            yield "with_swap", x, [y]
            yield "swap", x, swapped


def halves(labels: Labels) -> None:
    """Keep both orientations separate for support checks on directed edges."""
    Tally.header("half", "panel", "rule")
    left, right = (
        [Selection(x, y, int(b).bit_length(), other) for x, y, _, b, *other in rows(s)]
        for s in ("half0", "half1")
    )
    for half, (data, alternate) in enumerate(((left, right), (right, left))):
        other = {x: y for x, y, _, _ in alternate}
        for part in ("all", "alpha", "apart"):
            checks: defaultdict[str, Tally] = defaultdict(Tally)
            for label, x, options in suggestions(data, part):
                for y in options:
                    mark = labels.marks(x, y)
                    checks[label].add(mark, len(options))
                    if label == "selected" and other.get(x) == y:
                        checks["confirmed"].add(mark)
            for label, table in checks.items():
                table.report(half, part, label)
