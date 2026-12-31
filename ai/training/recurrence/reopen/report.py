"""Count exact continued openings, overlapping cuts, and contrasts on the same pages."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.recurrence.ledger import clean
from ai.training.recurrence.reopen.chain import NAMES, PAIRS, SIZES, pages

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.reopen.chain import Entry

HERE = Path(__file__).parent
CONTRASTS = (*PAIRS, (0, 2), (1, 3), (0, 5))
LENGTHS = (6, 12, 24, 36)
REMAINING = (0, 1, 6, 12, 24)


def targets(left: int) -> Iterator[tuple[str, int]]:
    """Report words with punctuation, an immediate End option and full endings."""
    yield "next", 1
    for k in LENGTHS:
        if k <= left:
            yield str(k), k
    for k in REMAINING:
        if k <= left:
            yield f"end{k}", left + 1


def returns(page: list[Entry]) -> list[Seq]:
    """First X position on a still-correct path, or beyond End for none."""
    unreachable = len(page) + 2
    slots = [[unreachable] * 3 for _ in range(len(page) + 6)]
    for i in range(len(page) - 1, -1, -1):
        t = page[i]
        for j, (_, b) in enumerate(PAIRS):
            d = SIZES[b]
            offset = t.offsets[j]
            if offset >= d:
                offset = d + slots[i + d][j]
            # Include the first error itself but nothing after it.
            if offset <= t.matched[b]:
                slots[i][j] = offset
    return [tuple(s) for s in slots[: len(page)]]


def add(c: Counter[str], page: list[Entry], t: Entry, k: int, slots: Seq) -> None:
    """Keep contrasts paired, including cuts where neither proposal was correct."""
    c["n"] += 1
    for i, name in enumerate(NAMES):
        if t.matched[i] >= k:
            c[name] += 1
    for j, (a, b) in enumerate(CONTRASTS):
        x, y = t.matched[a], t.matched[b]
        key = NAMES[a] + NAMES[b]
        if j < len(PAIRS) and slots[j] < k:
            c[key + "copied"] += 1
            c[key + "exact"] += y >= k
            c[key + "later"] += y >= k and slots[j] >= SIZES[b]
        if (x >= k) != (y >= k):
            direction = "gain" if y >= k else "loss"
            first = min(x, y)
            c[key + direction] += 1
            c[key + "after_" + direction] += first >= max(SIZES[a], SIZES[b])
            if j < len(PAIRS):
                # The writers agree up to this call, so this later cut is observable.
                calls, position = divmod(first, SIZES[b])
                offset = page[t.cut - 1 + calls * SIZES[b]].offsets[j]
                c[key + "at_x_" + direction] += position == offset


def pool(total: Counter[str], page: Counter[str]) -> None:
    """Count every lead once per sign, even if it contains many successful starts."""
    total.update(page)
    total["pages"] += 1
    for s in NAMES:
        total[s + "pages"] += page[s] > 0
    for a, b in CONTRASTS:
        key = NAMES[a] + NAMES[b]
        delta = page[NAMES[b]] - page[NAMES[a]]
        total[key + "plus"] += delta > 0
        total[key + "minus"] += delta < 0
        total[key + "best"] = max(total[key + "best"], delta)
        total[key + "worst"] = min(total[key + "worst"], delta)


def run(split: str) -> None:
    """Repeat each comparison excluding complete or long training overlaps."""
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    clear = clean(split)
    for page in pages(split):
        single: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        for t, slots in zip(page, returns(page), strict=True):
            for target, k in targets(t.left):
                add(single[("all", target)], page, t, k, slots)
                if t.used:
                    add(single[("gate", target)], page, t, k, slots)
        for (panel, target), c in single.items():
            pool(totals[(panel, target)], c)
            if page[0].row in clear:
                pool(totals[("clear" if panel == "all" else "clear_gate", target)], c)
    fields = [
        "gain",
        "loss",
        "after_gain",
        "after_loss",
        "plus",
        "minus",
        "best",
        "worst",
    ]
    moved = ("copied", "exact", "later", "at_x_gain", "at_x_loss")
    with (
        (HERE / f"{split}.hits.tsv").open("w", encoding="ascii") as hits,
        (HERE / f"{split}.pairs.tsv").open("w", encoding="ascii") as pairs,
    ):
        header = ["panel", "target", "cuts", "pages"]
        print(*header, *NAMES, *(n + "_pages" for n in NAMES), sep="\t", file=hits)
        print(*header, "a", "b", *fields, *moved, sep="\t", file=pairs)
        for (panel, target), c in sorted(totals.items()):
            prefix = (panel, target, c["n"], c["pages"])
            print(
                *prefix,
                *(c[n] for n in NAMES),
                *(c[n + "pages"] for n in NAMES),
                sep="\t",
                file=hits,
            )
            for i, j in CONTRASTS:
                a, b = NAMES[i], NAMES[j]
                key = a + b
                if c[b] - c[a] != c[key + "gain"] - c[key + "loss"]:
                    raise ValueError("Inconsistent comparison")
                tail = [str(c[key + f]) if (i, j) in PAIRS else "NA" for f in moved]
                print(
                    *prefix,
                    a,
                    b,
                    *(c[key + f] for f in fields),
                    *tail,
                    sep="\t",
                    file=pairs,
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
