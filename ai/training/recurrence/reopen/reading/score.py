"""Count paired, masked readings, including all abstentions in the denominators."""

from __future__ import annotations

from collections import Counter
from itertools import product
from typing import TYPE_CHECKING

from ai.training.recurrence.reopen.reading.packets import (
    HERE,
    METHODS,
    READERS,
    replay,
    sample,
)

if TYPE_CHECKING:
    from ai.training.recurrence.reading.deal import Display
    from ai.training.recurrence.reading.ratings import Judgment
    from ai.training.recurrence.reopen.reading.packets import Sample

type Votes = dict[Display, Judgment]


def describe(votes: Votes, rows: list[Sample]) -> None:
    """Report both readers' acceptance, grammaticality and possible damage separately."""
    print("method n abstain AA both_formed any_B any_X")
    for i, name in enumerate(METHODS):
        values = [votes[d] for row in rows if (d := row.displays[i])]
        print(
            name,
            len(rows),
            len(rows) - len(values),
            sum(v.accepts() for v in values),
            sum(v.formed() for v in values),
            sum("B" in v.grades for v in values),
            sum("X" in v.grades for v in values),
        )


def sensitivity(changes: list[int], sessions: list[set[str]]) -> tuple[float, float]:
    """Drop every page shown to a given reader in any condition, once per reader."""
    differences = []
    for tag, i in product("uv", range(READERS)):
        remaining = [
            x
            for x, seen in zip(changes, sessions, strict=True)
            if f"{tag}{i:02}" not in seen
        ]
        if not remaining:
            raise ValueError("One session covers an entire group")
        differences.append(100 * sum(remaining) / len(remaining))
    return min(differences), max(differences)


def compare(votes: Votes, rows: list[Sample]) -> None:
    """Include ties and restrict secondary counts to actually changed displays."""
    sessions = [
        {code for d in row.displays if d for code in votes[d].codes} for row in rows
    ]
    print("a b criterion gain loss changed a_changed b_changed low_pp high_pp")
    for i, j in ((0, 1), (0, 2), (1, 2), (0, 3)):
        pairs = [(row.displays[i], row.displays[j]) for row in rows]
        diff = [(a, b) for a, b in pairs if a != b]
        for criterion in ("accept", "form"):

            def passes(d: Display | None, metric: str = criterion) -> int:
                if not d:
                    return 0
                return int(
                    votes[d].accepts() if metric == "accept" else votes[d].formed()
                )

            delta = [passes(b) - passes(a) for a, b in pairs]
            lo, hi = sensitivity(delta, sessions)
            print(
                METHODS[i],
                METHODS[j],
                criterion,
                delta.count(1),
                delta.count(-1),
                len(diff),
                sum(passes(a) for a, _ in diff),
                sum(passes(b) for _, b in diff),
                f"{lo:.2f}",
                f"{hi:.2f}",
            )


def run() -> None:
    """Check the ledger against the original, already issued continuations."""
    rows = sample("test")
    votes = replay(rows, (HERE / "ratings.tsv").read_text(encoding="ascii"))
    print(
        len(votes),
        "unique displays",
        sum(v.common() != "?" for v in votes.values()),
        "same grade",
    )
    print("grades", sorted(Counter(v.grades for v in votes.values()).items()))
    for group in ("broad", "changed"):
        for long_only in (False, True):
            panel = [t for t in rows if t.group == group and (not long_only or t.long)]
            print(group, "long" if long_only else "all", len(panel))
            describe(votes, panel)
            compare(votes, panel)


if __name__ == "__main__":
    run()
