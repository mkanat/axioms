"""Compare frozen open continuations with earlier, independently read notices."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.parallel.revision.errata.collect import read
from ai.training.parallel.revision.errata.open.report import word
from ai.training.parallel.revision.errata.open.run import results
from ai.training.parallel.revision.errata.review import HERE, sample
from ai.training.parallel.revision.errata.run import Evidence

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.parallel.revision.errata.open.run import Result


def overlap() -> list[tuple[Result, str]]:
    """Match by ID and exact cut, checking the two spellings and phrase."""
    openings = {(q.name, q.row, q.stop): q for q in results("check")}
    with (HERE / "grades.tsv").open(encoding="utf-8") as f:
        grades = {uid: a + b for uid, a, b in (line.split() for line in f)}
    observations = sample(Evidence(read("learn")))
    if set(grades) != {e.label() for e in observations}:
        raise ValueError("Mismatched ratings")
    matched = []
    for e in observations:
        m = e.row
        q = openings.get((m.book, m.row, m.cut + 4 + len(m.bridge)))
        if q:
            if (q.x, q.target, q.bridge) != (m.x, m.y, " ".join(m.bridge)):
                raise ValueError("Mismatched prefix or continuation")
            matched.append((q, grades[e.label()]))
    print("Matched", len(matched), "of", len(observations), "earlier rated cases")
    return matched


def show(data: Sequence[tuple[Result, str]]) -> None:
    """Count by agreement on each direction and agreement on no correction."""
    print("Agreement", sorted(Counter(r for _, r in data).items()))
    for agreement in ("SS", "FF", "NN", "other"):
        rows = [
            q
            for q, r in data
            if (r if r in {"SS", "FF", "NN"} else "other") == agreement
        ]
        print(
            agreement,
            len(rows),
            "books",
            len({q.name for q in rows}),
            "direction",
            sorted(Counter(q.direction for q in rows).items()),
            "visible",
            sum(q.present for q in rows),
            "possible",
            sum(q.possible for q in rows),
            "hits",
            [
                (name, sum(word(q, name) for q in rows))
                for name in ("earlier", "simple", "directed", "ordered", "joint")
            ],
        )


if __name__ == "__main__":
    targets = overlap()
    print("All matched")
    show(targets)
    print("Strong phrases")
    show([(q, mark) for q, mark in targets if q.scope])
