"""Reproduce the additional source-choice comparisons made on development only."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.utterances.changes import load
from ai.training.utterances.observe import DATA, OUT, records
from ai.training.utterances.run import Changes, Openings, spell
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.run import Source

type Origin = tuple[int, int, int]


def counts(book: Index) -> tuple[Counter[Origin], Counter[Origin]]:
    """Count any other position at the same opening change, or just unchanged ones."""
    all_rows: Counter[Origin] = Counter()
    unchanged: Counter[Origin] = Counter()
    for a, b, i, j in records(OUT / "pairs"):
        left, right = book.starts[a], book.starts[b]
        x, y = book.text[left + i], book.text[right + i]
        u, v = book.text[left + j], book.text[right + j]
        for old, new, at, fixed in ((x, y, i, u == v), (u, v, j, x == y)):
            if old != new and at < 4:
                for key in ((old, new, at), (new, old, at)):
                    all_rows[key] += 1
                    if fixed:
                        unchanged[key] += 1
    return all_rows, unchanged


class Rankings:
    """Compare the same possible openings under alternative count priorities."""

    def __init__(self, book: Index, changes: Changes) -> None:
        """Store only training observations."""
        self.all, self.unchanged = counts(book)
        self.counts = changes.strength
        self.totals: Counter[int] = Counter()
        for (x, _), n in self.counts.items():
            self.totals[x] += n

    def winners(self, sources: Iterator[Source]) -> dict[str, Source]:
        """Retain the earliest source in each tie."""
        selected: dict[str, tuple[float, int, Source]] = {}
        for source in sources:
            old, new, at = source.old, source.new, source.at
            strength = self.counts[(old, new)]
            for label, score in (
                ("left", -at),
                ("right", at),
                ("same position", self.all[(old, new, at)]),
                ("unchanged", self.unchanged[(old, new, at)]),
                ("old", strength / self.totals[old] if strength else 0),
                (
                    "both",
                    strength / (self.totals[old] + self.totals[new]) if strength else 0,
                ),
            ):
                value = (float(score), -source.row, source)
                if label not in selected or value > selected[label]:
                    selected[label] = value
        return {name: entry[2] for name, entry in selected.items()}


def main() -> None:
    """Display exact endings for the source alternatives without using test data."""
    book = Index(DATA / "index")
    changes = Changes(load("after"), {}, {})
    ranking = Rankings(book, changes)
    items = panel("dev", 4)
    codes = [tuple(book.encode(q.prompt.split())) for q in items]
    prompts = Openings(book, codes, 4)
    total: dict[str, Counter[str]] = defaultdict(Counter)
    for q, p in zip(items, codes, strict=True):
        selected = ranking.winners(prompts.rows(p))
        proposals = {r: changes.continuations(r, 4) for r in set(selected.values())}
        for method, source in selected.items():
            for style in ("copy", "oneway", "both"):
                total[method][style] += (
                    spell(book, proposals[source][style]) == q.target
                )
    for method, result in total.items():
        print(method, dict(result))


if __name__ == "__main__":
    main()
