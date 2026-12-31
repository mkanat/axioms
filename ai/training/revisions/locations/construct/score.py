"""Grade whole paragraphs first. Keep independent count and coordinate checks."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from operator import add
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.locations.construct import feasible, prepare, records, write

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.locations.construct.paths import Text
    from ai.training.revisions.locations.construct.records import Entry
    from ai.training.revisions.locations.construct.write import Action

type Key = tuple[str, ...]
type Vector = tuple[int, ...]
ALL = ("visible", "old", "subset", *write.METHODS)
REFERENCES = ("visible", "old", "subset", "ordinal", "greedy", "primary")
PAIRED = tuple(f"{name}_{k}" for k in REFERENCES for name in ("gain", "loss"))


class Table:
    """Accumulate only numeric results for publication."""

    def __init__(self, keys: Key, names: Key) -> None:
        """Record column names independently of the order of the data."""
        self.keys = keys
        self.names = names
        self.values: dict[Key, list[int]] = {}

    def record(self, key: Key, amounts: Vector) -> None:
        """Use the same offered row totals in each selected stratum."""
        if key in self.values:
            self.values[key] = list(map(add, self.values[key], amounts))
        else:
            if len(key) != len(self.keys) or len(amounts) != len(self.names):
                raise ValueError("Unexpected table width")
            self.values[key] = list(map(int, amounts))

    def publish(self, path: Path) -> None:
        """Preserve every original denominator and the joint success counts."""
        with path.open("w", encoding="ascii") as out:
            print(*self.keys, *self.names, file=out, sep="\t")
            for key, row in sorted(self.values.items()):
                print(*key, *row, file=out, sep="\t")


class Answers(NamedTuple):
    """Compare simultaneous proposals at all gaps."""

    choices: dict[str, Action]
    whole: dict[str, Text]
    correct: set[str]


def answers(item: Entry) -> Answers:
    """Include both copies and the stronger conditional-copy control."""
    choices = item.answer.choices()
    subset = item.answer.length == len(item.y)
    choices["visible"] = ()
    choices["subset"] = choices["primary"] if subset else ()
    texts: dict[Action, Text] = {}
    for action in set(choices.values()):
        gap_ids = tuple(j for j, _ in action)
        if tuple(sorted(set(gap_ids))) != gap_ids:
            raise ValueError("Duplicate or reversed intervals")
        texts[action] = write.construct(item.y, action)
    whole = {name: texts[edits] for name, edits in choices.items()}
    whole["old"] = item.x
    if subset and whole["primary"] != item.x:
        raise ValueError(
            "An embedded visible sequence failed to reconstruct the earlier row"
        )
    for name in ("primary", "latest", "all_agree", "extreme_agree", "one_token"):
        support = (
            item.answer.required
            if name in {"primary", "latest"}
            else item.answer.optional
        )
        if len(whole[name]) - len(item.y) not in support:
            raise ValueError("Length outside the saved path support")
    return Answers(
        choices, whole, {k for k, text in whole.items() if text == item.full}
    )


def groups(item: Entry) -> Iterator[str]:
    """Every additional subset is a grading diagnostic."""
    yield "all"
    yield item.when
    if item.address.old == -1:
        yield "no_source"
    elif item.x != item.full:
        yield "changed"
    else:
        yield "same"
    if item.y == item.full:
        yield "clean"
    elif item.x != item.full:
        yield "both_wrong"
    if not item.y:
        yield "empty_visible"


def uncertainty(item: Entry, solved: set[str]) -> Vector:
    """Check what can be inferred about the number and content of inserted words."""
    out = item.answer
    actual = len(item.address.hidden)
    possible = feasible.reachable(
        item.x,
        item.y,
        item.full,
        out,
        exact="primary" in solved,
    )
    spare = len(item.x) - out.length
    if min(out.required) < 0 or max(out.optional) > spare:
        raise ValueError("Infeasible insertion count")
    available = Counter(item.x)
    required = Counter(word for _, words in item.gaps for word in words)
    if possible.optional and not required <= available:
        raise ValueError("A transferred word has no source")
    return (
        1,
        actual,
        required.keys() <= available.keys(),
        required <= available,
        len(item.x) + 1,
        actual <= len(item.x),
        spare + 1,
        actual <= spare,
        len(out.required),
        actual in out.required,
        len(out.required) == 1,
        out.required == (actual,),
        max(out.required) - min(out.required) + 1 != len(out.required),
        len(out.optional),
        actual in out.optional,
        len(out.optional) == 1,
        out.optional == (actual,),
        max(out.optional) + 1 != len(out.optional),
        len(out.ambiguous),
        possible.required,
        possible.optional,
        "primary" in solved,
    )


def gap_counts(item: Entry, action: Action, *, hit: bool) -> Vector:
    """Separate exact hidden runs from equivalent placements of repeated words."""
    targets = dict(item.gaps)
    requested = len(targets)
    correct = correct_tokens = wrong = clean = proposed = 0
    for j, words in action:
        proposed += len(words)
        if j not in targets:
            clean += 1
        elif targets[j] == words:
            correct += 1
            correct_tokens += len(words)
        else:
            wrong += 1
    return (
        1,
        len(item.y) + 1,
        requested,
        len(item.address.hidden),
        len(action),
        proposed,
        correct,
        correct_tokens,
        wrong,
        clean,
        action == item.gaps,
        hit and action != item.gaps,
    )


class Results:
    """Report direct comparisons on the same paragraphs and whole articles."""

    def __init__(self) -> None:
        """Specify all measured quantities, including both directions of change."""
        keys = ("sample", "method")
        self.scores = Table(keys, ("n", "exact", "right_length", "modified", *PAIRED))
        self.gaps = Table(
            keys,
            (
                "n",
                "gaps",
                "missing_runs",
                "missing_tokens",
                "offers",
                "tokens",
                "correct_runs",
                "correct_run_tokens",
                "wrong_run",
                "clean_gap",
                "all_gaps_exact",
                "text_only_exact",
            ),
        )
        self.counts = Table(
            ("sample",),
            (
                "n",
                "removed",
                "earlier_inventory",
                "enough_occurrences",
                "broad_choices",
                "broad_hit",
                "spare_choices",
                "spare_hit",
                "required_choices",
                "required_hit",
                "required_single",
                "required_single_hit",
                "required_holes",
                "optional_choices",
                "optional_hit",
                "optional_single",
                "optional_single_hit",
                "optional_holes",
                "ambiguous_gaps",
                "required_text",
                "optional_text",
                "primary_text",
            ),
        )
        self.pages = Table(keys, ("pages", "all_exact", "some_exact", *PAIRED))

    def question(self, item: Entry, reply: Answers, subsets: tuple[str, ...]) -> None:
        """Count correct words against the complete later reference."""
        bounds = uncertainty(item, reply.correct)
        for name in subsets:
            self.counts.record((name,), bounds)
        for method in ALL:
            hit = method in reply.correct
            gains = tuple(
                score
                for ref in REFERENCES
                for score in (
                    hit and ref not in reply.correct,
                    not hit and ref in reply.correct,
                )
            )
            text = reply.whole[method]
            result = (1, hit, len(text) == len(item.full), text != item.y, *gains)
            for label in subsets:
                self.scores.record((label, method), result)
            if method in reply.choices:
                counts = gap_counts(item, reply.choices[method], hit=hit)
                for label in subsets:
                    self.gaps.record((label, method), counts)

    def page(self, source: Iterator[Entry]) -> None:
        """Aggregate by article before comparing gains and losses on long pages."""
        hits: dict[str, Counter[str]] = defaultdict(Counter)
        n: Counter[str] = Counter()
        for item in source:
            reply = answers(item)
            subsets = tuple(groups(item))
            self.question(item, reply, subsets)
            for label in subsets:
                hits[label].update(reply.correct)
                n[label] += 1
        for label, page in hits.items():
            for method in ALL:
                exact = page[method]
                changes = tuple(
                    score
                    for ref in REFERENCES
                    for score in (exact > page[ref], exact < page[ref])
                )
                self.pages.record(
                    (label, method), (1, exact == n[label], exact > 0, *changes)
                )

    def publish(self, work: Path) -> None:
        """Publish all counts separately from the private reconstruction files."""
        self.scores.publish(work / "scores.tsv")
        self.pages.publish(work / "pages.tsv")
        self.gaps.publish(work / "gaps.tsv")
        self.counts.publish(work / "support.tsv")


def run(split: str, case: str) -> None:
    """Evaluate every supplied page in its recorded order."""
    totals = Results()
    seen: set[int] = set()
    for page, batch in groupby(
        records.records(split, case), key=lambda item: item.address.page
    ):
        if page in seen:
            raise ValueError("Page split across batches")
        seen.add(page)
        totals.page(batch)
    totals.publish(prepare.base(split, case))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    parser.add_argument("case", choices=prepare.CASES)
    args = parser.parse_args()
    run(args.split, args.case)
