"""Recompute exact four-word successes and the published per-article comparisons."""

from __future__ import annotations

from collections import defaultdict
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.audit.inputs import (
    DATA,
    WRITERS,
    draw,
    ledger,
    lines,
    response,
)
from ai.training.simple.reading.verify_construction.placements import CONTROLS, TABLES

if TYPE_CHECKING:
    from ai.training.simple.reading.audit.numbers import Case
    from ai.training.simple.reading.verify_construction.placements import Choice, Words
    from ai.training.simple.reading.verify_construction.replay import Split

RESULTS = Path(__file__).resolve().parents[1] / "results"
METHODS = (*TABLES, *CONTROLS)
SCORES = (
    "group method n answered none tied position phrase exact moved exact_moved "
    "outside_source outside_train outside_both exact_outside_source "
    "exact_outside_train exact_outside_both"
)
CHANGES = "group against n move_only other_only both neither"
type Groups = dict[str, set[int]]
type Table = dict[tuple[str, str], tuple[int, ...]]


def contains(text: Words, run: Words) -> bool:
    """Search a complete opening for the consecutive words."""
    return bool(run) and any(
        text[i : i + len(run)] == run for i in range(len(text) - len(run) + 1)
    )


class Trial(NamedTuple):
    """Preserve the intended position and the two complete, different paragraphs."""

    case: Case
    source: Words
    simple: Words

    def exchanged(self) -> Words:
        """Reverse only the two marked four-digit words."""
        a, b = self.case.a, self.case.b
        words = list(self.source)
        words[a], words[b] = words[b], words[a]
        return tuple(words)

    def goal(self) -> Words:
        """Recover the exact Simple triple before the selected value."""
        k = self.case.pivot
        return self.simple[k - 3 : k]

    def targets(self) -> tuple[Words, Words]:
        """Specify the two complete continuations required for one success."""
        words = self.goal()
        return (*words, self.case.x), (*words, self.case.y)

    def scores(self, decision: Choice, seen: set[Words]) -> tuple[int, ...]:
        """Render the actual final word from each of the two supplied sources."""
        ok = decision.status == "ok"
        output = (
            tuple(
                (*decision.text, text[decision.origin])
                for text in (self.source, self.exchanged())
            )
            if ok
            else ()
        )
        hit = output == self.targets()
        in_place = decision.origin == self.case.a
        triple = decision.text == self.goal()
        if hit != (in_place and triple):
            raise ValueError(f"Inconsistent exact answer on {self.case.key}")
        fresh = ok and not contains(self.source, decision.text)
        unseen = ok and decision.text not in seen
        return (
            ok,
            decision.status == "pass",
            decision.status == "tie",
            in_place,
            triple,
            hit,
            decision.moved,
            hit and decision.moved,
            fresh,
            unseen,
            fresh and unseen,
            hit and fresh,
            hit and unseen,
            hit and fresh and unseen,
        )


def groups(split: Split, both: set[int], seen: set[Words]) -> Groups:
    """Form the balanced set before requiring room for the three hidden words."""
    cells: dict[tuple[bool, bool], list[int]] = {
        (a, b): [] for a in (True, False) for b in (True, False)
    }
    for i in sorted(both, key=lambda i: draw("balanced", split.cases[i].case.key)):
        case = split.cases[i].case
        cells[(case.a < case.b, case.x < case.y)].append(i)
    count = min(map(len, cells.values()))
    balanced = {i for ids in cells.values() for i in ids[:count]}
    result: Groups = defaultdict(set)
    for i in split.prompts:
        trial = split.cases[i]
        case = trial.case
        result["all"].add(i)
        if i in both:
            result["both"].add(i)
        if i in balanced:
            result["balanced"].add(i)
        result["earlier" if case.a < case.b else "later"].add(i)
        three = trial.goal()
        if not contains(trial.source, three):
            result["triple_absent_source"].add(i)
        if three not in seen:
            result["triple_absent_train"].add(i)
        original, exchanged = trial.targets()
        for width in (2, 4):
            old = contains(trial.source, original[-width:])
            if old != contains(trial.exchanged(), exchanged[-width:]):
                raise ValueError(f"Exchange changed copying status on {case.key}")
            if not old:
                result[f"new_{width}"].add(i)
                if width == 4:
                    digits = any(map(str.isdigit, "".join(three)))
                    result["new_4_with_digit" if digits else "new_4_no_digit"].add(i)
                    if three not in seen:
                        result["new_4_absent_train"].add(i)
    return result


def live(split: Split) -> Groups:
    """Check prompt order and score the free writers from their raw replies."""
    root = DATA / "reading" / "carry"
    order = sorted(
        (draw("carry", trial.case.key, gap, variant), i, gap, variant)
        for i, trial in split.cases.items()
        for gap in (0, 3)
        if trial.case.pivot >= gap
        for variant in ("original", "exchange", "withhold")
    )
    prompts = lines(root / f"{split.part}.prompts.tsv")
    for (_, i, gap, variant), line in zip(order, prompts, strict=True):
        trial = split.cases[i]
        ordinary = list(trial.exchanged() if variant == "exchange" else trial.source)
        if variant == "withhold":
            ordinary[trial.case.a] = ordinary[trial.case.b] = "□"
        prefix = trial.simple[: trial.case.pivot - gap]
        if line != " ".join(ordinary) + "\t" + " ".join(prefix):
            raise ValueError(f"Different free prompt on {trial.case.key}")
    found = {name: (set[int](), set[int]()) for name in WRITERS}
    expected = set(product(range(len(order)), WRITERS))
    path = root / f"{split.part}.replies.tsv"
    for page, cut, name, stop, text in ledger(path, "page cut method stop words"):
        expected.remove((int(page), name))
        _, i, gap, variant = order[int(page)]
        trial = split.cases[i]
        if int(cut) != trial.case.pivot - gap:
            raise ValueError(f"Incorrect free cut {page}")
        output = response(text, stop)
        if output and gap == 3 and variant != "withhold":
            index = int(variant == "exchange")
            if tuple(output[0].split(" ")[:4]) == trial.targets()[index]:
                found[name][index].add(i)
    if expected:
        raise ValueError("Missing free reply")
    return {"live_" + k: a & b for k, (a, b) in found.items()}


def check(path: Path, header: str, expected: Table) -> None:
    """Compare every public field, including rows with zero successes."""
    for group, name, *fields in ledger(path, header):
        if tuple(map(int, fields)) != expected.pop((group, name), None):
            raise ValueError(f"Different {group} {name} at {path}")
    if expected:
        raise ValueError(f"Missing rows at {path}")


def validate(split: Split, both: set[int], seen: set[Words]) -> None:
    """Count every article once and compare all pairs of methods with move."""
    study = groups(split, both, seen)
    success = live(split)
    totals: Table = {}
    changes: Table = {}
    for name in METHODS:
        flags = {
            i: split.cases[i].scores(split.decisions[(i, name)], seen)
            for i in split.prompts
        }
        success[name] = {i for i, f in flags.items() if f[5]}
        for group, ids in study.items():
            fields = zip(*(flags[i] for i in ids), strict=True)
            totals[(group, name)] = (len(ids), *(sum(column) for column in fields))
    for group, ids in study.items():
        for name, hits in success.items():
            if name != "move":
                changes[(group, name)] = (
                    len(ids),
                    *(
                        sum((i in success["move"], i in hits) == pair for i in ids)
                        for pair in (
                            (True, False),
                            (False, True),
                            (True, True),
                            (False, False),
                        )
                    ),
                )
    print(
        split.part,
        len(split.decisions),
        "decisions",
        len(totals),
        "counts",
        len(changes),
        "comparisons",
    )
    root = RESULTS / split.part
    check(root / "collections.tsv", SCORES, totals)
    check(root / "collections_changes.tsv", CHANGES, changes)
    mixed = {i for i in split.prompts if split.decisions[(i, "move")].mixed}
    print(
        split.part,
        "mixed movement among best plans",
        len(mixed),
        "exact",
        len(mixed & success["move"]),
    )
