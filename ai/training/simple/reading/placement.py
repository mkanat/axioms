"""Score proposed positions, paired changes and orientation sensitivity by article."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from dataclasses import dataclass, field
from math import hypot, sqrt
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import carry, decisions, number, roles, unshared
from ai.training.simple.reading.corpus import SPLITS, rank
from ai.training.simple.reading.record import digest, rate, report, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence
    from pathlib import Path

    from ai.training.simple.reading.roles import Article, Matrix, Pair

type View = tuple[Pair, Pair]
type Comparison = tuple[str, str]
ORDER = (1, 0, -1)
BASE = ("signed", "unordered", "continuous", "nearest")
FAMILY = (
    "actual",
    "forward",
    "back",
    "pairs",
    "equal_mass",
    "changed_mass",
    "letters",
    "anywhere",
    "one_article",
    "signed",
    "unordered",
    "continuous",
    "mirror",
    "crossed",
    "ordinal",
)
MODES = ("single", "sum", "strict")


def decide(mode: str, matrix: Matrix) -> int | None:
    """Prefer the earlier or later source position, keeping unresolved cases."""
    a, b, c, d = matrix
    if mode == "strict":
        return roles.reciprocal(matrix)
    if mode == "sum":
        a, b = a + d, b + c
    elif mode != "single":
        raise ValueError(mode)
    return None if a == b else int(a < b)


@dataclass(slots=True)
class Issue:
    """Attach group labels only after all proposed positions have been computed."""

    answer: int
    second: bool
    marks: set[str] = field(default_factory=lambda: {"all"})
    scores: dict[str, Matrix] = field(default_factory=dict)

    def grade(self, name: str, mode: str) -> int:
        """Give correct, unresolved and wrong one, zero and negative one."""
        if mode != "single" and not self.second:
            raise ValueError("No joint task")
        choice = decide(mode, self.scores[name])
        return 0 if choice is None else 1 if choice == self.answer else -1

    def annotate(self) -> None:
        """Mark specific failures or conflicts of the literal position controls."""
        for name in BASE:
            if decide("single", self.scores[name]) is None:
                self.marks.add(name + "_tie")
        for name in ("signed", "unordered"):
            if self.scores[name][:2] == (0, 0):
                self.marks.add(name + "_empty")
        if self.grade("unordered", "single") * self.grade("actual", "single") == -1:
            self.marks.add("unordered_opposes_actual")


class Inventory(NamedTuple):
    """Constrain ledger replay by article set, rule inventory and optional masks."""

    items: dict[int, Issue]
    rules: set[str]
    masks: dict[int, tuple[int, int]]

    def check(self, i: int, data: Matrix, fields: list[str], *, training: bool) -> None:
        """Check the withheld task, abstention and any mask sizes."""
        trial = self.items[i]
        if (data[2:] == (-1, -1)) == trial.second:
            raise ValueError(("Missing position", i))
        if self.masks:
            if tuple(map(int, fields)) != self.masks[i]:
                raise ValueError("Context availability changed")
            if self.masks[i][0] < 4 and roles.reciprocal(data) is not None:
                raise ValueError("Claimed reciprocity with an empty context")
        elif training:
            vote = roles.reciprocal(data)
            check = (-1 if vote is None else vote, trial.answer)
            if tuple(map(int, fields)) != check:
                raise ValueError("Incorrect strict assignment")
        elif fields:
            raise ValueError("Unexpected answer field")


def attach(questions: Inventory, path: Path, *, training: bool) -> None:
    """Replay every decision before adding the simple order alternatives."""
    projected = bool(questions.masks)
    header = unshared.HEADER if projected else decisions.HEADER
    if training and not projected:
        header = (*header, "decision", "answer")
    with path.open(encoding="ascii") as f:
        records = csv.reader(f, delimiter="\t", strict=True)
        if tuple(next(records)) != header:
            raise ValueError("Unexpected decision header")
        for row, name, a, b, c, d, *other in records:
            i = int(row)
            trial = questions.items[i]
            data = (int(a), int(b), int(c), int(d))
            if name in trial.scores or name not in questions.rules:
                raise ValueError(("Unexpected decision", i, name))
            questions.check(i, data, other, training=training)
            trial.scores[name] = data
    for q in questions.items.values():
        if q.scores.keys() != questions.rules:
            raise ValueError("Incomplete decision ledger")
        if "first" not in q.scores:
            q.scores["first"] = (1, 0, 0, 1)


def roles_inventory(part: str, hidden: list[Article]) -> Inventory:
    """Use the same article universe for single and paired decisions when available."""
    if part == "training":
        return Inventory(
            {x.who.row: Issue(x.crossed, second=True) for x in hidden}, set(FAMILY), {}
        )
    cases = number.cohort(part)
    groups = carry.memberships(cases, number.challenge(part, cases))
    items = {}
    for q in cases:
        trial = Issue(int(q.site.original > q.site.other), q.simple.count(q.y) == 1)
        trial.marks.update(
            name
            for name, ids in groups.items()
            if q.who in ids and name in {"balanced", "both", "new_2", "new_4"}
        )
        if trial.second:
            trial.marks.add("secondary")
        items[q.who.row] = trial
    study = Inventory(items, {*FAMILY, *decisions.RULES, "first", "nearest"}, {})
    attach(study, decisions.OUT / f"{part}.tsv", training=False)
    for case in cases:
        q = study.items[case.who.row]
        i, j = sorted((case.site.original, case.site.other))
        smaller = case.source[i] < case.source[j]
        q.scores["smaller"] = (1, 0, 0, 1) if smaller else (0, 1, 1, 0)
        q.annotate()
    return study


def masked_inventory(part: str, hidden: list[Article], prior: set[View]) -> Inventory:
    """Check disjoint spelling, presence of shared words and whole-window repetition."""
    cases = hidden if part == "training" else unshared.pages(part)
    items = {}
    masks = {}
    seen = set(prior)
    for item in sorted(cases, key=lambda x: rank("fresh", x.who.code())):
        reveal = unshared.project(item)
        q = Issue(item.crossed, second=True)
        if reveal.nonempty == 4:
            q.marks.add("four")
        if not reveal.removed:
            q.marks.add("no_removal")
        view = (reveal.prompts, reveal.sources)
        if part != "training" and view not in seen:
            q.marks.add("fresh")
            if reveal.nonempty == 4:
                q.marks.add("fresh_four")
        seen.add(view)
        i = item.who.row
        items[i] = q
        masks[i] = (reveal.nonempty, reveal.removed)
    methods = {"A"} if part == "training" else {*unshared.METHODS, *unshared.PROBES}
    return Inventory(items, methods, masks)


def stats(grades: list[int]) -> tuple[int, int, int, str]:
    """Give a tie half credit, retaining every integer observation."""
    return (
        grades.count(1),
        grades.count(0),
        grades.count(-1),
        rate(sum(grades) / 2 + len(grades) / 2, len(grades)),
    )


def mean_balance(left: list[int], right: list[int]) -> str:
    """Give each orientation half the weight or decline if either is absent."""
    if not left or not right:
        return "-"
    return f"{0.5 + (sum(left) / len(left) + sum(right) / len(right)) / 4:.6f}"


def accuracy(issues: Sequence[Issue], rule: str, mode: str) -> tuple[object, ...]:
    """Show the different sample sizes behind ordinary and balanced rates."""
    a, b = (
        [q.grade(rule, mode) for q in issues if q.answer == orientation]
        for orientation in range(2)
    )
    return len(issues), *stats(a + b), *stats(a), *stats(b), mean_balance(a, b)


def variance(x: list[float]) -> float:
    """Return the sample variance of differences divided by the article count."""
    n = len(x)
    if n < 2:
        raise ValueError("No paired dispersion from one article")
    mean = sum(x) / n
    return sum((d - mean) ** 2 for d in x) / ((n - 1) * n)


def change(
    issues: Sequence[Issue],
    before: Comparison,
    after: Comparison,
) -> tuple[object, ...]:
    """Count all nine transitions, including gains or losses through ties."""
    counts: Counter[tuple[int, int]] = Counter()
    earlier: list[float] = []
    later: list[float] = []
    for q in issues:
        a, b = q.grade(*before), q.grade(*after)
        counts[(a, b)] += 1
        (earlier if not q.answer else later).append((b - a) / 2)
    entire = earlier + later
    by_order = "-"
    if earlier and later:
        delta = (sum(earlier) / len(earlier) + sum(later) / len(later)) / 2
        by_order = f"{delta:.6f}"
    dispersion = "-"
    if min(len(earlier), len(later)) >= 2:
        se = hypot(sqrt(variance(earlier)), sqrt(variance(later))) / 2
        dispersion = f"{se:.6f}"
    return (
        len(issues),
        *(counts[(a, b)] for a in ORDER for b in ORDER),
        rate(sum(entire), len(entire)),
        f"{sqrt(variance(entire)):.6f}" if len(entire) >= 2 else "-",
        by_order,
        dispersion,
    )


def subsets(
    sample: Inventory, *, masked: bool
) -> Iterator[tuple[str, str, list[Issue]]]:
    """Use most diagnostic subsets for the main question only."""
    questions = list(sample.items.values())
    groups = {g for q in questions for g in q.marks}
    for mode in MODES:
        if masked and mode == "single":
            continue
        for group in sorted(groups):
            if (
                not masked
                and mode != "single"
                and group not in {"all", "balanced", "both", "new_4"}
            ):
                continue
            items = [
                q
                for q in questions
                if group in q.marks and (mode == "single" or q.second)
            ]
            if items:
                yield mode, group, items


def scores(sample: Inventory, *, masked: bool) -> Iterator[Iterable[object]]:
    """Compute raw, directional and balanced performance on the indicated questions."""
    for mode, group, items in subsets(sample, masked=masked):
        for name in sorted(items[0].scores):
            yield mode, group, name, *accuracy(items, name, mode)


def contrasts(
    labels: dict[str, Matrix], mode: str, *, masked: bool
) -> Iterator[tuple[Comparison, Comparison]]:
    """Match each proposed rule to alternatives on the identical articles."""
    focal = unshared.MAIN if masked else "actual"
    if focal not in labels:
        return
    for other in sorted(labels):
        if other != focal:
            yield (other, mode), (focal, mode)
    if masked:
        yield ("A", mode), ("projected_extension", mode)
        if mode == "sum":
            yield (focal, "strict"), (focal, mode)
        return
    if "second" in labels:
        for other in ("actual", "opposite", "by_order", "revealed", "all_correct"):
            yield (other, mode), ("second", mode)
    if mode == "sum":
        for name in ("actual", "unordered", "signed", "second"):
            if name in labels:
                yield (name, "single"), (name, mode)


def differences(sample: Inventory, *, masked: bool) -> Iterator[Iterable[object]]:
    """Show where a new observation changes an earlier decision."""
    for mode, group, items in subsets(sample, masked=masked):
        if group not in {"all", "balanced", "four", "fresh", "no_removal"}:
            continue
        for before, after in contrasts(items[0].scores, mode, masked=masked):
            yield group, *before, *after, *change(items, before, after)


RATES = (
    "mode group rule n win tie loss rate "
    "earlier_win earlier_tie earlier_loss earlier_rate "
    "later_win later_tie later_loss later_rate equal_rate"
)
CHANGES = (
    "group before mode_before after mode_after n "
    "ww wt wl tw tt tl lw lt ll delta se equal_delta equal_se"
)


def publish(
    part: str, prior: set[View], hidden: list[Article], *, verify: bool
) -> None:
    """Publish separate ledgers for the literal and disjoint roles."""
    training = part == "training"
    paths = []
    for masked in (False, True):
        stem = "unshared" if masked else "positions"
        ledger = (unshared.OUT if masked else decisions.OUT) / f"{part}.tsv"
        data = (
            masked_inventory(part, hidden, set() if training else prior)
            if masked
            else roles_inventory(part, hidden)
        )
        if masked or training:
            attach(data, ledger, training=training)
        table = tsv(RATES, scores(data, masked=masked))
        contrasts_text = tsv(CHANGES, differences(data, masked=masked))
        report(part, f"{stem}.tsv", table, verify=verify)
        if contrasts_text.count("\n") > 1:
            report(part, f"{stem}_changes.tsv", contrasts_text, verify=verify)
        paths.append(ledger)
        print(part, stem, len(data.items), "cases")
        del data
    report(part, "positions.sha256", digest(paths), verify=verify)


def main() -> None:
    """Replay training decisions and score the supplied evaluation parts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=("training", *SPLITS))
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    known, hidden = roles.train()
    prior = {
        (result.prompts, result.sources)
        for group in (known, hidden)
        for article in group
        for result in (unshared.project(article),)
    }
    del known
    for part in args.parts:
        publish(part, prior, hidden, verify=args.verify)


if __name__ == "__main__":
    main()
