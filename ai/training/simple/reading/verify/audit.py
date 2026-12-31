"""Check information boundaries and article-paired contrasts on development pages."""

from __future__ import annotations

from itertools import product
from math import sqrt
from statistics import mean, stdev

from ai.training.simple.reading.verify import projected, replay


def check_boundaries() -> None:
    """Exercise window ends, mixed tokens, repeated projections and reciprocal ties."""
    tokens = [
        "before",
        "a",
        "b",
        "c",
        "d",
        "XV2",
        "²",
        "1990",
        "f",
        ",",
        "g",
        "٢٠٠٠",
        "h",
        "i",
        "after",
    ]
    want = (
        (-6, "a"),
        (-5, "b"),
        (-4, "c"),
        (-3, "d"),
        (1, "f"),
        (2, ","),
        (3, "g"),
        (5, "h"),
        (6, "i"),
    )
    if replay.context(tokens, 7, 14) != want or replay.context(tokens, 0, 0):
        raise AssertionError("The window lost a gap or extended beyond a boundary")
    if replay.unique(["1990", "1990", "0999", "٢٠٠٠", "20000"]) != {"0999": 2}:
        raise AssertionError("Four-digit singleton filter failed")
    sample = ["text", "in", "1990", ",", "in", "2000"]
    e = replay.example(1, sample, sample, (2, 5), (2, 5))
    counts = replay.observe([e], "actual")
    if counts[((-1, "in"), (-1, "in"))] != 1:
        raise AssertionError("Multiple mentions were counted as separate pages")
    for a, b, c, d in product(range(4), repeat=4):
        votes = (a - b, d - c, a - c, d - b)
        want_decision = 0 if min(votes) > 0 else 1 if max(votes) < 0 else -1
        if replay.mutual((a, b, c, d)) != want_decision:
            raise AssertionError("The four strict comparisons disagree")


def check_mask() -> dict[int, int]:
    """Exchange both values and truncate Simple at the first gap after selection."""
    chosen = {e.row: e for e in replay.queries("dev")}
    for row, simple, ordinary in replay.pages("dev"):
        if row not in chosen:
            continue
        query = chosen[row]
        p, _, i, j = query.positions
        ordinary[i], ordinary[j] = ordinary[j], ordinary[i]
        edited = replay.example(row, simple[:p], ordinary, (p, None), (i, j))
        if edited.windows != query.windows._replace(second=None):
            raise AssertionError(f"Hidden data affected the first comparison on {row}")
    print(len(chosen), "unchanged contexts after exchange and truncation")
    for split in projected.PARTS:
        for article in replay.pairs(split):
            query_mask = projected.suppress(article)
            left = {x for side in query_mask.rows for _, x in side}
            right = {x for side in query_mask.columns for _, x in side}
            if left & right or any(not x.isalpha() for x in left | right):
                raise AssertionError(
                    f"Shared or nonalphabetic evidence on {split} {article.row}"
                )
    return {row: e.answer for row, e in chosen.items()}


def contrasts(truth: dict[int, int]) -> None:
    """Describe paired changes with approximate 95 percent normal intervals."""
    _, records = replay.records(replay.OUTPUT / "dev.tsv")

    def credit(index: int, rule: str) -> float:
        first, second, *_ = records[(index, rule)]
        return 0.5 if first == second else float((first < second) == truth[index])

    print("control\tmean difference (pp)\tlower\tupper")
    for rule in ("crossed", "ordinal", "second", "first", "signed", "unordered"):
        changes = [100 * (credit(i, "actual") - credit(i, rule)) for i in truth]
        center = mean(changes)
        width = 1.96 * stdev(changes) / sqrt(len(changes))
        print(f"{rule}\t{center:.2f}\t{center - width:.2f}\t{center + width:.2f}")


if __name__ == "__main__":
    check_boundaries()
    contrasts(check_mask())
