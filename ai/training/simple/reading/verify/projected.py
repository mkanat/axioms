"""Replay four-origin assignments after suppressing shared spellings."""

from __future__ import annotations

from collections import Counter
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.verify import replay

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.reading.verify.replay import (
        Edge,
        Example,
        Matrix,
        Window,
        Word,
    )

RESULTS = replay.ROOT / "reading" / "unshared"
OUTPUT = replay.OUTPUT / "unshared"
PARTS = ("dev", "calibrate")


class Question(NamedTuple):
    """Supply only the words and positions that survive the mask."""

    row: int
    rows: tuple[Window, Window]
    columns: tuple[Window, Window]
    removed: int


def suppress(article: Example) -> Question:
    """Remove the union of all cross-edition alphabetic overlaps."""
    a, b, c, d = article.windows
    if b is None:
        raise ValueError("Missing second target")
    shared = {x for _, x in a + b} & {y for _, y in c + d}
    masked = [
        tuple((i, x) for i, x in w if x.isalpha() and x not in shared)
        for w in (a, b, c, d)
    ]
    left, right, early, late = masked
    removed = sum(x.isalpha() and x in shared for _, x in a + b + c + d)
    return Question(article.row, (left, right), (early, late), removed)


def literal(article: Example) -> int:
    """Compare multiset intersections before suppression."""
    a, b, c, d = article.windows
    if b is None:
        raise ValueError("Missing second target")
    left, right, early, late = (
        Counter(x for i, x in side if i < 0) for side in (a, b, c, d)
    )
    return replay.mutual(
        (
            (left & early).total(),
            (left & late).total(),
            (right & early).total(),
            (right & late).total(),
        )
    )


class Table(NamedTuple):
    """Compare article support under both possible assignments."""

    aligned: Counter[Edge]
    crossed: Counter[Edge]
    familiar: frozenset[Word] = frozenset()

    def allows(self, edge: Edge, rule: str) -> bool:
        """Restrict observations under the specified control."""
        (i, x), (j, y) = edge
        if rule == "mirror":
            edge = ((i, x), (-j, y))
        if rule == "familiar" and not self.familiar.issuperset(edge):
            return False
        if rule == "occupancy":
            edge = ((i, ""), (j, ""))
        if rule == "anywhere":
            edge = ((0, x), (0, y))
        if rule == "unrelated_spelling" and (x[:2] == y[:2] or x[-2:] == y[-2:]):
            return False
        yes, no = self.aligned[edge], self.crossed[edge]
        if rule == "swapped":
            yes, no = no, yes
        return yes >= 2 and (rule == "repeated" or yes > no)

    def matrix(self, query: Question, rule: str) -> Matrix:
        """Count each supported position once within a proposed pairing."""
        a, b, c, d = (
            replay.vertices(edge for edge in product(x, y) if self.allows(edge, rule))
            for x, y in product(query.rows, query.columns)
        )
        return a, b, c, d


def encode(article: Example, rule: str) -> Example:
    """Apply each control to the training observations before deduplication."""

    def recode(window: Window | None) -> Window:
        return tuple(
            (0 if rule == "anywhere" else i, "" if rule == "occupancy" else x)
            for i, x in window or ()
            if x.isalpha()
        )

    a, b, c, d = map(recode, article.windows)
    return article._replace(windows=replay.Windows(a, b, c, d))


def tally(articles: list[Example], rule: str = "signed") -> Table:
    """Keep distinct page counts in the two directions."""
    return Table(
        replay.observe((encode(e, rule) for e in articles), "actual"),
        replay.observe((encode(e, rule) for e in articles), "crossed"),
    )


def additions(
    b: list[Example], projected: dict[int, int]
) -> Iterator[tuple[tuple[str, ...], list[Example]]]:
    """Keep the same B articles across all literal assignment controls."""
    inferred = [e._replace(answer=value) for e in b if (value := literal(e)) >= 0]
    print("literal", len(inferred), "projected", len(projected))
    yield (
        (
            "literal_extension",
            "swapped",
            "repeated",
            "mirror",
            "unrelated_spelling",
            "familiar",
        ),
        inferred,
    )
    yield ("anywhere",), inferred
    yield ("occupancy",), inferred
    yield ("reverse_extension",), [e._replace(answer=1 - e.answer) for e in inferred]
    yield ("order_extension",), [e._replace(answer=0) for e in inferred]
    selected = {e.row for e in inferred}
    yield ("reveal_extension",), [e for e in b if e.row in selected]
    yield (
        ("projected_extension",),
        [e._replace(answer=projected[e.row]) for e in b if e.row in projected],
    )


def evaluate(
    part: str, queries: list[Question], table: Table, rules: tuple[str, ...]
) -> dict[int, int]:
    """Save matrices and identify the strict reciprocal alignments."""
    decisions: dict[int, int] = {}
    with (OUTPUT / f"{part}.tsv").open("a", encoding="utf-8") as dest:
        for query in queries:
            nonempty = sum(bool(w) for w in query.rows + query.columns)
            for rule in rules:
                matrix = table.matrix(query, rule)
                print(
                    query.row,
                    rule,
                    *matrix,
                    nonempty,
                    query.removed,
                    sep="\t",
                    file=dest,
                )
                if (
                    rule == "A"
                    and nonempty == 4
                    and (choice := replay.mutual(matrix)) >= 0
                ):
                    decisions[query.row] = choice
    return decisions


def run() -> None:
    """Recompute the questions and train each table from its allowed articles."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for split in ("training", *PARTS):
        (OUTPUT / f"{split}.tsv").write_text(
            "row\trule\ta\tb\tc\td\tnonempty\tremoved\n", encoding="utf-8"
        )
    a, b = replay.training()
    base = tally(a)
    seen: Counter[Word] = Counter()
    for article in a:
        seen.update({word for window in article.windows for word in window or ()})
    familiar = frozenset(word for word, n in seen.items() if n >= 2)
    projected = evaluate("training", [suppress(e) for e in b], base, ("A",))
    queries = {part: [suppress(e) for e in replay.pairs(part)] for part in PARTS}
    for part, items in queries.items():
        evaluate(part, items, base, ("A",))
    for rules, articles in additions(b, projected):
        if rules[0] in {"anywhere", "occupancy"}:
            extra = tally(a + articles, rules[0])
        else:
            extra = tally(articles)._replace(familiar=familiar)
            extra.aligned.update(base.aligned)
            extra.crossed.update(base.crossed)
        for part, items in queries.items():
            evaluate(part, items, extra, rules)
        del extra


def verify() -> None:
    """Compare every matrix, gap count, and question identifier."""
    for part in ("training", *PARTS):
        name = f"{part}.tsv"
        replay.check_table(OUTPUT / name, RESULTS / name)


if __name__ == "__main__":
    run()
    verify()
