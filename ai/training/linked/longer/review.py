"""Prepare independent blinded readings of new words, controls and linked texts."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.linked.longer.collect import OUT
from ai.training.linked.longer.evaluate import PRIMARY, read
from ai.training.linked.questions import utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.longer.evaluate import Trial
    from ai.training.linked.questions import Words

RATINGS = Path(__file__).with_name("judgments.tsv")
SIDES = ("a", "b", "c")


class Case(NamedTuple):
    """One candidate, its comparison and the reference utterance."""

    cohort: str
    source: Words
    options: dict[str, Words]
    hit: bool


def eligible(t: Trial, cohort: str) -> bool:
    """Choose difficult comparisons without selecting for successful generation."""
    answers = t.guesses
    if cohort == "single":
        return t.ids.panel == "single" and t.required() >= 3
    if cohort == "supplied":
        return len(t.new(answers[PRIMARY])) >= 3
    if cohort == "changed":
        return answers[PRIMARY] != answers["base"]
    return bool(
        answers["common_new"]
        and answers["mix_new"]
        and answers["common_new"] != answers["mix_new"]
    )


def cases() -> Iterator[Case]:
    """Sample disjoint groups in four specified cohorts."""
    rows = utterances("test")
    tests = sorted(
        (a for a, _ in read("test", rows)),
        key=lambda t: number("long read " + repr(t.ids)),
    )
    used: set[int] = set()
    for name in ("single", "supplied", "changed", "via"):
        k = 0
        for t in tests:
            if t.ids.group in used or not eligible(t, name):
                continue
            used.add(t.ids.group)
            first, second = (
                ("common_new", "mix_new") if name == "via" else (PRIMARY, "base")
            )
            a, p = t.prompt
            choices = {
                "a": p + t.guesses[first],
                "b": p + t.guesses[second],
                "c": rows[min(t.ids.targets)].words,
            }
            yield Case(name, a, choices, t.guesses[first] in t.answers)
            k += 1
            if k == 50:
                break


def display(i: int, c: Case, side: str) -> tuple[str, str]:
    """Conceal all provenance with fresh opaque identifiers."""
    text = " ".join(c.source) + "\t" + " ".join(c.options[side])
    uid = hashlib.sha256(f"longer {i} {side} {text}".encode()).hexdigest()[:14]
    return uid, text


def build() -> None:
    """Save the independently shuffled pairs, leaving out the other proposals."""
    items = list(cases())
    for side in SIDES:
        reports = sorted(display(i, c, side) for i, c in enumerate(items))
        if len({uid for uid, _ in reports}) != len(items):
            raise ValueError("Duplicate ID")
        with (OUT / f"blind-{side}.tsv").open("w", encoding="utf-8") as data:
            for uid, pair in reports:
                print(uid, pair, sep="\t", file=data)
        print(side, len(reports))


def score() -> None:
    """Measure agreement, naturalness and meaning preservation with two readers."""
    lines = RATINGS.read_text(encoding="utf-8").splitlines()
    evidence = {k: (int(x), int(y)) for k, x, y in map(str.split, lines)}
    if len(evidence) != len(lines) or {v for row in evidence.values() for v in row} - {
        0,
        1,
        2,
    }:
        raise ValueError("Invalid ratings")
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for i, c in enumerate(cases()):
        accepted = {}
        for side in SIDES:
            key, _ = display(i, c, side)
            x, y = evidence.pop(key)
            accepted[side] = min(x, y) == 2
            entry = totals[(c.cohort, side)]
            entry["N"] += 1
            entry["agreement"] += x == y
            entry["natural"] += min(x, y) >= 1
            entry["preserved"] += accepted[side]
            entry["exact"] += c.hit
            entry["both"] += c.hit and accepted[side]
        baseline = totals[(c.cohort, "a")]
        baseline["gains"] += accepted["a"] and not accepted["b"]
        baseline["losses"] += accepted["b"] and not accepted["a"]
    if evidence:
        raise ValueError("Extra judgments")
    for key, counts in totals.items():
        print(*key, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", action="store_true")
    if parser.parse_args().score:
        score()
    else:
        build()
