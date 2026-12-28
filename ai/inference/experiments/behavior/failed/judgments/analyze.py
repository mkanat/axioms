"""Test the paper's rules on unmodified selections from each model."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.behavior.failed.judgments.words import WORDS, questions
from ai.inference.tools.audit.audit import Index, Row

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.judgments.words import Question

type Answers = dict[Question, str]
type Displays = dict[Question, tuple[str, str]]
TRIPLES = tuple(combinations(WORDS, 3))
REPEATS = 100


def read(source: Path, words: tuple[str, ...] = WORDS) -> dict[str, Displays]:
    """Require both raw answers to every distinct question exactly once per model."""
    models: dict[str, Displays] = {}
    with source.open(encoding="utf-8") as file:
        rows = csv.reader(file)
        if next(rows, []) != ["model", "anchor", "left", "right", "answer", "swapped"]:
            raise ValueError("Unexpected answer columns")
        for model, a, b, c, first, second in rows:
            data = models.setdefault(model, {})
            if (a, b, c) in data or {first, second} - {b, c, "equal", "abstain"}:
                raise ValueError("Duplicate question or unknown answer")
            data[(a, b, c)] = first, second
    expected = {q for triple in combinations(words, 3) for q in questions(*triple)}
    if not models or any(data.keys() != expected for data in models.values()):
        raise ValueError("Missing or unexpected question")
    return models


def rules(answers: dict[str, str]) -> tuple[bool, bool]:
    """Check the General Rules of Equality and Favor separately on three anchors."""
    equality = favor = True
    for a, choice in answers.items():
        if choice == "equal":
            b, c = (x for x in answers if x != a)
            equality &= (answers[b], answers[c]) in {(c, b), (a, a), ("equal", "equal")}
        else:
            third = next(x for x in answers if x not in {a, choice})
            favor &= answers[choice] == a or answers[third] == choice
    return equality, favor


@cache
def possible(q: Question, at_left: str, at_right: str) -> tuple[str, ...]:
    """Enumerate legal answers given just the other two anchors' judgments."""
    a, b, c = q
    return tuple(
        choice
        for choice in (b, c, "equal")
        if all(rules({a: choice, b: at_left, c: at_right}))
    )


def _mode(q: Question, data: Answers) -> str | None:
    """Predict by the most frequent answer to this pair at all other anchors."""
    a, b, c = q
    votes = Counter(
        data[(x, b, c)] for x in WORDS if x != a and (x, b, c) in data
    ).most_common()
    if not votes or (len(votes) > 1 and votes[0][1] == votes[1][1]):
        return None
    return votes[0][0]


def triangles(data: Answers, *, baseline: bool = True) -> Counter[str]:
    """Withhold each anchor in turn and distinguish missing evidence from ambiguity."""
    count: Counter[str] = Counter(
        correct=0, wrong=0, correct_equal=0, missed_equal=0, false_equal=0
    )
    for triple in TRIPLES:
        keys = questions(*triple)
        known = {q[0]: data[q] for q in keys if q in data}
        if len(known) == 3:
            equality, favor = rules(known)
            count["complete"] += 1
            count["break_equality"] += int(not equality)
            count["break_favor"] += int(not favor)
            count["invalid"] += int(not (equality and favor))
        for q in keys:
            a, b, c = q
            if b not in known or c not in known:
                count["missing_premise"] += 1
                continue
            allowed = possible(q, known[b], known[c])
            if len(allowed) != 1:
                count["ambiguous"] += 1
                continue
            if a not in known:
                count["missing_target"] += 1
                continue
            prediction, actual = allowed[0], known[a]
            correct = prediction == actual
            count["correct" if correct else "wrong"] += 1
            if "equal" in {prediction, actual}:
                if correct:
                    count["correct_equal"] += 1
                else:
                    count[
                        "false_equal" if prediction == "equal" else "missed_equal"
                    ] += 1
            if baseline and (vote := _mode(q, data)) is not None:
                count["vote_available"] += 1
                count["vote_correct"] += int(vote == actual)
                count["paired_rule_correct"] += int(correct)
    return count


def _consistent(rows: list[Row], *, local: bool = False) -> bool:
    # Index checks the observed inequalities after identifying equal differences.
    try:
        Index(rows, local=local)
    except ValueError:
        return False
    return True


def four(data: Answers) -> dict[str, int | bool]:
    """Check whether separately valid triangles admit a joint ordering."""
    records = {
        (a, b, c): Row(
            a, b, c, "equal" if x == "equal" else "left" if x == b else "right"
        )
        for (a, b, c), x in data.items()
    }
    groups = {t: [records[q] for q in questions(*t) if q in records] for t in TRIPLES}
    invalid = {t for t, rows in groups.items() if not _consistent(rows)}
    count: Counter[str] = Counter(
        all_complete=0,
        inconsistent_face=0,
        complete=0,
        complete_invalid=0,
        complete_cross_anchor=0,
        partial=0,
        partial_invalid=0,
        partial_cross_anchor=0,
    )
    for quartet in combinations(WORDS, 4):
        faces = tuple(combinations(quartet, 3))
        count["all_complete"] += int(all(len(groups[t]) == 3 for t in faces))
        if any(t in invalid for t in faces):
            count["inconsistent_face"] += 1
            continue
        rows = [row for t in faces for row in groups[t]]
        key = "complete" if len(rows) == 12 else "partial"
        count[key] += 1
        if not _consistent(rows):
            count[key + "_invalid"] += 1
            if _consistent(rows, local=True):
                count[key + "_cross_anchor"] += 1
    return {**count, "global_consistent": _consistent(list(records.values()))}


def _shuffle(data: Answers, rng: Random) -> Answers:
    """Relabel alternatives independently at each anchor, moving answers with them."""
    mappings = {}
    for a in WORDS:
        others = [w for w in WORDS if w != a]
        mappings[a] = dict(zip(others, rng.sample(others, len(others)), strict=True))
    shuffled: Answers = {}
    for (a, b, c), answer in data.items():
        mapping = mappings[a]
        x, y = sorted((mapping[b], mapping[c]), key=WORDS.index)
        shuffled[(a, x, y)] = mapping.get(answer, answer)
    return shuffled


def _pair_shuffle(data: Answers, rng: Random) -> Answers:
    """Keep stable slots and exact answer frequencies for each alternative pair."""
    shuffled: Answers = {}
    for b, c in combinations(WORDS, 2):
        slots = [(a, b, c) for a in WORDS if (a, b, c) in data]
        votes = [data[q] for q in slots]
        rng.shuffle(votes)
        shuffled.update(zip(slots, votes, strict=True))
    return shuffled


def report(displays: Displays) -> dict[str, dict[str, int | bool]]:
    """Report Selection, logical predictions, controls and global consistency."""
    stable = {q: x for q, (x, y) in displays.items() if x == y and x != "abstain"}
    ties = sum("abstain" in pair for pair in displays.values())
    rng = Random(1729)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible control
    controls: Counter[str] = Counter()
    for _ in range(REPEATS):
        controls.update(triangles(_shuffle(stable, rng), baseline=False))
    rng.seed(1729)
    votes: Counter[str] = Counter()
    for _ in range(REPEATS):
        votes.update(triangles(_pair_shuffle(stable, rng), baseline=False))
    return {
        "selection": {
            "stable": len(stable),
            "stable_equal": sum(choice == "equal" for choice in stable.values()),
            "changed": len(displays) - len(stable) - ties,
            "changed_to_or_from_equal": sum(
                x != y and "equal" in {x, y} and "abstain" not in {x, y}
                for x, y in displays.values()
            ),
            "first_both_times": sum(
                answer == (b, c) for (_, b, c), answer in displays.items()
            ),
            "second_both_times": sum(
                answer == (c, b) for (_, b, c), answer in displays.items()
            ),
            "logit_tie": ties,
        },
        "triangles": dict(triangles(stable)),
        "four": four(stable),
        "relabel_totals": dict(controls),
        "pair_shuffle_totals": dict(votes),
    }


def main() -> None:
    """Read the saved model answers without loading weights or using a network."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, nargs="?", default=Path(__file__).with_name("answers.csv")
    )
    models = read(parser.parse_args().source)
    print(json.dumps({name: report(data) for name, data in models.items()}, indent=2))


if __name__ == "__main__":
    main()
