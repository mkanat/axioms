"""Tabulate joint and independent displacement support at each opening."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.paths.sample import MISSING, claims, numbers, visible

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


class Answer(NamedTuple):
    """Final literal and matrix widths, offered alternatives and substitutions."""

    literal: int
    matrix: int
    offered: int
    admitted: int
    changes: int


class Opening(NamedTuple):
    """The same visible cut under all three definitions of a retained ending."""

    number: int
    one: int
    three: int
    matrix: int
    clear: int
    answers: tuple[Answer, ...]


def read(path: Path) -> Iterator[Opening]:
    """Read the C++ measurements in the original claim order."""
    for record in Struct("<25I").iter_unpack(path.read_bytes()):
        yield Opening(
            record[0],
            record[1],
            record[2],
            record[3],
            record[4],
            tuple(Answer(*record[j : j + 5]) for j in range(5, 25, 5)),
        )


type Groups = dict[tuple[str, int, str], Counter[str]]


def bounds(row: Counter[str], a: Answer, origin: int, g: int, h: int) -> None:
    """Check and count three ways of retaining the earlier positions."""
    row["n"] += 1
    if not origin:
        row["silent"] += 1
        return
    literal = a.literal >= origin + h
    fixed = a.matrix >= origin + h
    all_pairs = a.matrix == g + h
    if (literal or all_pairs) and not fixed:
        raise ValueError("Fixed matrix rejected an implied placement")
    row["wider"] += g > origin
    row["literal"] += literal
    row["fixed"] += fixed
    row["maximal"] += all_pairs
    row["gain"] += all_pairs and not literal
    row["loss"] += literal and not all_pairs
    row["any"] += a.matrix > h
    row["alone"] += a.matrix == h
    row["absent"] += a.matrix < h
    row["new"] += a.literal < h
    row["new_fixed"] += fixed and a.literal < h
    row["new_maximal"] += all_pairs and a.literal < h


def admission(row: Counter[str], a: Answer, h: int) -> None:
    """Separate a lack of alternative votes from rejection of other votes."""
    row["n"] += 1
    row["new"] += a.literal < h
    row["offered"] += a.offered
    row["admitted"] += a.admitted
    row["no_other"] += not a.offered
    row["accept_other"] += a.admitted > 0
    if a.admitted > a.offered or (h == 1 and a.admitted > a.changes):
        raise ValueError("Impossible alternative count")
    if a.changes != MISSING:
        row["nested"] += 1
        row["zero"] += a.changes == 0
        row["one"] += a.changes == 1
        row["two_to_seven"] += 2 <= a.changes < 8
        row["eight_plus"] += a.changes == 8


def group(item: Opening, tests: Groups, first: Groups) -> None:
    """Group responses by screen, initial ending and first successful width."""
    if item.three > item.one or item.one > item.matrix:
        raise ValueError("Incompatible alignments")
    for name, a in zip(
        ("next", "six", "three_1", "joint_1"), item.answers, strict=True
    ):
        if a.literal == MISSING:
            continue
        h = 1 if name == "next" else 6
        if not a.literal <= a.matrix <= item.matrix + h or (a.literal >= 2) != (
            a.matrix >= 2
        ):
            raise ValueError("Bad extension")
        for clear in range(item.clear + 1):
            bounds(tests[(name, clear, "one")], a, item.one, item.matrix, h)
            bounds(tests[(name, clear, "three")], a, item.three, item.matrix, h)
            if name in {"next", "six"} and a.matrix > h:
                amount = item.matrix + h - a.matrix
                band = str(amount) if amount < 3 else "3+"
                for code in ("all", band):
                    admission(first[(name, clear, code)], a, h)


def save(path: Path, groups: Groups, labels: str, counts: str) -> None:
    """Publish grouped counts with an explicit column order."""
    with path.open("w", encoding="utf-8", newline="") as stream:
        table = csv.writer(stream, delimiter="\t", lineterminator="\n")
        table.writerow([*labels.split(), *counts.split()])
        for key, row in sorted(groups.items()):
            table.writerow([*key, *(row[name] for name in counts.split())])


def report(out: Path) -> None:
    """Summarize the fixed positions and the alternatives still allowed."""
    tests: Groups = defaultdict(Counter)
    first: Groups = defaultdict(Counter)
    for item in read(out / "matrix"):
        group(item, tests, first)
    save(
        out / "matrix.tsv",
        tests,
        "writer clear start",
        "n silent wider literal fixed maximal gain loss any alone absent new new_fixed new_maximal",
    )
    save(
        out / "admission.tsv",
        first,
        "writer clear release",
        "n new offered admitted no_other accept_other nested zero one two_to_seven eight_plus",
    )


class Decision(NamedTuple):
    """The answer supplied before looking beyond the cut."""

    number: int
    width: int
    held: int
    count: int
    word: int


def decisions(path: Path) -> Iterator[Decision]:
    """Read the separate stream of next-Mass choices."""
    for values in Struct("<5I").iter_unpack(path.read_bytes()):
        yield Decision(*values)


def check_choice(item: Opening, choice: Decision, truth: int, one: int) -> None:
    """Verify the two implications of a unique forced answer."""
    if item.number != choice.number or item.matrix != choice.width:
        raise ValueError("Wrong forced alignment")
    if (
        choice.held > choice.width
        or bool(choice.held) != bool(choice.count)
        or (choice.word != MISSING) != (choice.count == 1)
    ):
        raise ValueError("Invalid record of choices")
    if (
        choice.word != MISSING
        and choice.held <= item.one
        and one not in {MISSING, 0, choice.word}
    ):
        raise ValueError("Unexplained disagreement with a literal vote")
    if not truth:
        return
    answer = item.answers[0]
    if (choice.word == truth) != (answer.changes == 0):
        raise ValueError("Uniqueness criterion failed")
    if answer.matrix > 1:
        width = answer.matrix - 1
        if choice.held < width or (
            choice.held == width and choice.count != min(2, 1 + answer.changes)
        ):
            raise ValueError("Admission and issued alternatives disagree")


def score(base: Path, split: str, out: Path, *, pilot: bool) -> None:
    """Measure complete coverage and the comparison on the answered subset."""
    starts, text = (
        numbers(base / "prose" / split / name) for name in ("starts", "text")
    )
    results: Groups = defaultdict(Counter)
    stream = decisions(out / "forced")
    row = 0
    for item, prior in zip(read(out / "matrix"), claims(out / "claims"), strict=True):
        if item.number * 11400714819323198485 % (1 << 64) >= 1 << (58 if pilot else 50):
            continue
        choice = next(stream)
        row, pos = visible(starts, prior, row)
        truth = text[pos + 1]
        one = prior.next_word[0]
        check_choice(item, choice, truth, one)
        if not truth:
            continue
        labels = ["all", ("none", "unique", "tie")[choice.count]]
        if choice.count == 1:
            labels.append("wider" if choice.held > item.one else "within")
        for clear in range(item.clear + 1):
            for label in labels:
                r = results[("next", clear, label)]
                r["n"] += 1
                r["released"] += 0 < choice.held < choice.width
                r["hits"] += choice.word == truth
                r["one"] += one == truth
                r["agree"] += choice.word == one
                r["wins"] += choice.word == truth and one != truth
                r["losses"] += choice.word != truth and one == truth
                r["new_hit"] += (
                    choice.word == truth and item.answers[0].literal <= item.one
                )
    if next(stream, None) is not None:
        raise ValueError("Extra decisions")
    save(
        out / "forced.tsv",
        results,
        "writer clear group",
        "n released hits one agree wins losses new_hit",
    )
