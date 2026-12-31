"""Check whether an unaltered training occurrence at the selected B and C suffices."""

from __future__ import annotations

import argparse
import csv
from array import array
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.recurrence.checks.limits import literal_support
from ai.training.recurrence.checks.rebuild import BASE, STUDY

if TYPE_CHECKING:
    from ai.training.recurrence.checks.limits import Record, Words


def width_count(index: Index, start: int, cut: int, left: Words, c: int) -> int:
    """Count all feasible opening widths producing this same witness."""
    if not index.words[index.text[start]].isalpha():
        return 0
    n = 0
    rare = False
    for w in range(1, min(5, cut - start - c - len(left)) + 1):
        token = index.text[start + w - 1]
        if index.words[token].isalpha():
            rare |= index.frequency(token) < 100_000
            if rare and tuple(index.text[start + w : start + w + len(left)]) == left:
                n += 1
    return n


def unaltered(index: Index, prefix: Words, answer: Words, item: Record) -> int:
    """Find the true answer directly in training, then look back to both origins."""
    width, b, c = map(int, (item["w"], item["b"], item["c"]))
    left = prefix[width : width + b]
    words = prefix[-c:] + answer
    if max(words) >= len(index.words):
        return 0
    # Check whole training occurrences regardless of whether they returned X.
    offset, posts = min(
        ((i, index.witnesses(words[i : i + 3], 3)) for i in range(len(words) - 2)),
        key=lambda pair: len(pair[1]),
    )
    pattern = array("I", words)
    n = 0
    for pos in posts:
        cut = pos - offset - 2 + c
        if cut >= c and index.text[cut - c : cut + 6] == pattern:
            start = index.starts[index.row(cut)]
            n += width_count(index, start, cut, left, c)
    return n


def score(index: Index, line: Words, m: Record, s: Record, t: Counter[str]) -> None:
    """Compare the exact answer against the two sets of literal proposals."""
    cut = int(m["cut"])
    answer = line[cut : cut + 6]
    if len(answer) != 6:
        return
    truth = " ".join(map(str, answer))
    raw = unaltered(index, line[:cut], answer, m)
    suffix = literal_support(index, line[cut - int(s["width"]) : cut + 6])
    top = int(m["literal_vote"].split()[0])
    if raw > top or (truth == m["literal"] and raw != top):
        raise ValueError("Wrong literal donor count")
    t["n"] += 1
    t["raw"] += truth == m["literal"]
    t["raw_top"] += raw == top
    t["raw_any"] += raw > 0
    t["suffix_any"] += suffix > 0
    t["union"] += raw + suffix > 0
    t["moved"] += truth == m["move"]
    t["new"] += truth == m["move"] and raw + suffix == 0


def run(split: str) -> None:
    """Repeat the availability comparison using only the original result tables."""
    index = Index(BASE / "index")
    with (STUDY / f"{split}.new").open(encoding="utf-8") as extra:
        for word in extra:
            index.ids[word.rstrip("\n")] = len(index.ids)
    totals: Counter[str] = Counter()
    with (
        (BASE / f"{split}.txt").open(encoding="utf-8") as text,
        (STUDY / f"{split}.tsv").open(encoding="utf-8") as moves,
        (STUDY.parent / "suffix" / f"{split}.tsv").open(encoding="utf-8") as ends,
    ):
        current = -1
        line: Words = ()
        for m, s in zip(
            csv.DictReader(moves, delimiter="\t"),
            csv.DictReader(ends, delimiter="\t"),
            strict=True,
        ):
            if (m["row"], m["cut"]) != (s["row"], s["cut"]):
                raise ValueError("Different cuts")
            n, _, _, start = map(int, m["move_vote"].split())
            if n < 2 or start >= 6 or m["move"] == s["whole"]:
                continue
            while current < int(m["row"]):
                current += 1
                line = tuple(index.ids[w] for w in next(text).casefold().split())
            score(index, line, m, s, totals)
    print(*totals)
    print(*totals.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
