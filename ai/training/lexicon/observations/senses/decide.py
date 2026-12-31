"""Answer the prefix questions from book columns, without loading the answer key."""

from __future__ import annotations

import json
import subprocess
from itertools import starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.senses.screen import WORK, build
from ai.training.lexicon.observations.senses.training import TRAIN

if TYPE_CHECKING:
    from collections.abc import Sequence


class Evidence(NamedTuple):
    """Number of supporting positions and jointly witnessed pairs of positions."""

    single: int
    joint: int


class Result(NamedTuple):
    """The row counts and five scope or direction checks for a visible context."""

    rows: int
    kept: int
    signed: Evidence
    reflected: Evidence
    anywhere: Evidence
    omitted: Evidence
    equal: Evidence


class Prefix(NamedTuple):
    """Book IDs for an origin and its preceding position."""

    origin: int
    previous: int


def matches() -> dict[int, Result]:
    """Read the counts of positions and the counts of position pairs."""
    result: dict[int, Result] = {}
    with (WORK / "agreements.tsv").open(encoding="ascii") as f:
        for row in f:
            q, n, kept, *raw = map(int, row.split())
            parts = list(starmap(Evidence, zip(raw[::2], raw[1::2], strict=True)))
            if q in result or len(parts) != 5:
                raise ValueError("Invalid record")
            result[q] = Result(
                n, kept, parts[0], parts[1], parts[2], parts[3], parts[4]
            )
    return result


def prefixes() -> dict[int, Prefix]:
    """Verify that no continuation request supplies positions beyond the origin."""
    before: dict[int, Prefix] = {}
    with (WORK / "questions.tsv").open(encoding="ascii") as f:
        for row in f:
            q, flag, origin, omit, mask, *context = map(int, row.split())
            if flag:
                if any(context[6:]) or omit or mask & ~63 or len(context) != 12:
                    raise ValueError("Unexpected future position")
                before[q] = Prefix(origin, context[5])
    return before


def best(scores: dict[int, Result], group: Sequence[int]) -> list[int]:
    """Prefer joint support, then individual support. Preserve every remaining tie."""
    order = {i: scores[i].signed[::-1] for i in group}
    optimum = max(order.values())
    return [i for i in group if order[i] == optimum]


def choose() -> None:
    """Keep the literal, all candidates, selected candidates and matched selections."""
    results = matches()
    visible = prefixes()
    seen: set[int] = set()
    with (
        (WORK / "groups.jsonl").open(encoding="utf-8") as f,
        (WORK / "decisions.jsonl").open("w", encoding="utf-8") as choices,
    ):
        for row in f:
            key: int
            groups: list[list[int]]
            key, groups = json.loads(row)
            literal, suggested, *others = groups
            if key in seen:
                raise ValueError("Repeated continuation")
            if (
                len(others) != 5
                or len(literal) != 1
                or not suggested
                or any(len(control) != len(suggested) for control in others)
                or any(i not in visible for group in groups for i in group)
            ):
                raise ValueError("Unexpected candidates")
            seen.add(key)
            options = {
                "literal": [literal],
                "selected": [best(results, suggested)],
                "all": [suggested],
                "replaced": [best(results, item) for item in others],
                "all_replaced": others,
            }
            print(json.dumps([key, options]), file=choices)
    print(len(seen), "prefixes answered")


if __name__ == "__main__":
    subprocess.run([build(WORK, "compare"), TRAIN, WORK], check=True)
    choose()
