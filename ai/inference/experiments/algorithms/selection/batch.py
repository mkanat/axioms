"""Choose an index when the actual batch is available before setup.

A preview reads the shapes of the questions, never their answers. Charge it
to setup. For arriving questions use Promote instead. Both select full answer
sets even when the performance heuristic makes a poor choice.
"""

from __future__ import annotations

import sys
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.selection import (
    balanced,
    batches,
    promote,
    reuse,
    words,
)
from ai.inference.experiments.algorithms.selection.dispatch import (
    _dense,  # ruff: ignore[import-private-name]  # Same criterion as Adaptive.
    select,
)
from ai.inference.experiments.algorithms.selection.retain import RetainingSelector

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Setup, Suite
    from ai.inference.experiments.algorithms.cases import Decision, Query, Row

SEED = 71342561


def batch(facts: list[Decision], questions: list[Query]) -> RetainingSelector:
    """Look ahead for nesting or frequent Collections and reuse the chosen index."""
    count = len(questions)
    index = "auto"
    if count < 6 and any(promote.Promote.wide(*q) for q in questions):  # ruff: ignore[reimplemented-starmap]  # Keep the exact timed loop.
        index = "closure" if _dense(facts) else "search"
    elif count >= max(512, len(facts) // 12):
        collections = sum(
            isinstance(p, tuple) or isinstance(x, tuple) or isinstance(y, tuple)
            for p, x, y in questions
        )
        if 4 * collections >= count:
            index = "closure"
    return RetainingSelector(facts, count, adaptive=True, index=index)


def suites(rows: list[Row]) -> dict[str, Suite]:
    """Test the revised choices on new draws and measure their costs on controls."""
    words_suites = words.suites(rows)
    mixture = words_suites["words_mix"][0]
    policies: dict[str, Setup] = {
        "Adaptive": partial(select, adaptive=True),
        "Batch": lambda c: batch(c.facts, c.questions),
    }
    small: dict[str, Setup] = {
        **policies,
        "Promote": lambda c: promote.Promote(c.facts, len(c.questions)),
        "ClosureOnly": partial(select, index="closure"),
    }
    word_methods: dict[str, Setup] = {
        **policies,
        "ClosureOnly": partial(select, index="closure"),
    }
    return {
        "short": (partial(batches.generate, n=56, count=4, kind="mixed"), small),
        "narrow": (partial(promote.compact, count=4), small),
        "sparse": (
            partial(batches.generate, n=112, count=4, kind="mixed", stride=20),
            small,
        ),
        "word_1000": (mixture, word_methods),
        "word_3000": (partial(reuse.combine, mixture, batches=3), word_methods),
        "individual_3000": (words_suites["words_implied"][0], word_methods),
        **{
            name: (generate, {**policies, "Linear": methods["Linear"]})
            for name, (generate, methods) in balanced.suites().items()
            if name in {"extra", "grid", "unanimous", "opposed"}
        },
    }


if __name__ == "__main__":
    run(
        suites(cases.words(Path(sys.argv[1]))), Path(__file__).with_suffix(".csv"), SEED
    )
