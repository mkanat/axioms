"""Try separating the final words of the earlier independent requests."""

from __future__ import annotations

from collections import Counter
from itertools import batched
from typing import TYPE_CHECKING

from ai.training.discover_movements.requests import tasks
from ai.training.discover_movements.scope.derive import Nested

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.discover_movements.requests import Task


def summarize(scores: list[set[str]], name: str) -> None:
    """Use complete, exact outputs for the two different early words."""
    for label, panel in (
        ("overall", scores),
        ("short", scores[:64]),
        ("long", scores[64:]),
    ):
        each = Counter(x for use in panel for x in use)
        both = Counter(x for a, b in batched(panel, 2) for x in a & b)
        print(name, label, "individual", dict(sorted(each.items())))
        print(name, label, "pairs", dict(sorted(both.items())))


def study(items: Sequence[Task]) -> None:
    """Restrict design exploration to the earlier controlled prompts."""
    writer = Nested.collect(x.source for x in items)
    for n in (0, -1, -2, -3):
        answers = []
        for case in items:
            opening = case.prefix[:n] if n < 0 else case.prefix
            out = writer.write(case.source, opening)
            answers.append({k for k, v in out.items() if v == case.full})
        summarize(answers, f"opening{n}")
    summarize(
        [
            {k for k, v in writer.write(t.source, ()).items() if v == t.full}
            for t in items
        ],
        "no-opening",
    )


if __name__ == "__main__":
    study(list(tasks()))
