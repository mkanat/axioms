"""Diagnose what an ending preserves and what another possible row would permit."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.utterances.changes import load
from ai.training.utterances.measure import absent, cases
from ai.training.utterances.observe import DATA, OUT
from ai.training.utterances.run import Changes, Openings, spell
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.observe import Words
    from ai.training.utterances.run import Source


class Opportunities(NamedTuple):
    """Record all source lengths, marks and endings without seeing the answer."""

    source: Counter[Words]
    shifted: Counter[Words]
    length: Counter[int]
    mark: Counter[int]


def collect(changes: Changes, rows: Iterator[Source]) -> Opportunities:
    """Project every candidate and retain frequencies for modal controls."""
    source: Counter[Words] = Counter()
    shifted: Counter[Words] = Counter()
    lengths: Counter[int] = Counter()
    marks: Counter[int] = Counter()
    for row in rows:
        source[row.ending] += 1
        shifted[changes.changed_tail(row)] += 1
        lengths[len(row.ending) - 1] += 1
        marks[row.ending[-1]] += 1
    return Opportunities(source, shifted, lengths, marks)


def update(
    result: Counter[str], options: Opportunities, gold: Words, chosen: Words
) -> None:
    """Measure coverage separately from every actual choice."""
    length = len(gold) - 1
    mark = gold[-1]
    result["n"] += 1
    result["right length"] += length == len(chosen) - 1
    result["right mark"] += mark == chosen[-1]
    result["modal length"] += length == options.length.most_common(1)[0][0]
    result["modal mark"] += mark == options.mark.most_common(1)[0][0]
    result["modal source"] += gold == options.source.most_common(1)[0][0]
    result["modal projected"] += gold == options.shifted.most_common(1)[0][0]
    result["selected"] += chosen == gold
    result["possible length"] += length in options.length
    result["possible source"] += gold in options.source
    result["possible projected"] += gold in options.shifted
    result["added"] += gold in options.shifted and gold not in options.source
    result["removed"] += gold in options.source and gold not in options.shifted


def main() -> None:
    """Keep the observed End, then assess missed opportunities on the same panel."""
    book = Index(DATA / "index")
    normalized = Index(OUT / "normalized")
    items = panel("test", 4)
    prefixes = [tuple(book.encode(q.prompt.split())) for q in items]
    openings = Openings(book, prefixes, 4)
    shifts = Changes(load("after"), {}, {})
    results: dict[str, Counter[str]] = defaultdict(Counter)
    questions = cases(OUT, items, "test-4", earlier=False)
    for prefix, (q, row) in zip(prefixes, questions, strict=True):
        if not row["row"]:
            continue
        candidates = collect(shifts, openings.rows(prefix))
        expected = tuple(book.encode(q.target.split()))
        answer = tuple(book.encode(row["oneway"].split()))
        if answer not in candidates.shifted or spell(book, answer) != row["oneway"]:
            raise ValueError("Bad projection")
        update(results["all"], candidates, expected, answer)
        update(results[q.target.split()[-1]], candidates, expected, answer)
        if absent(normalized, q.target):
            update(results["unseen"], candidates, expected, answer)
    for group, stats in results.items():
        print(group, dict(stats))


def cuts() -> None:
    """Open the same held-out utterance after three, four, five or six words."""
    summaries: dict[int, dict[int, tuple[str, str, str, str]]] = {}
    for width in (3, 4, 5, 6):
        items = panel("test", width)
        summaries[width] = {
            q.uid: (q.prompt + " " + q.target, q.target, r["copy"], r["oneway"])
            for q, r in cases(OUT, items, f"test-{width}", earlier=False)
        }
    shared = set.intersection(*(set(rows) for rows in summaries.values()))
    print(len(shared), "shared test IDs")
    for width, rows in summaries.items():
        total: Counter[str] = Counter()
        for uid in shared:
            row, gold, source, answer = rows[uid]
            if row != summaries[4][uid][0]:
                raise ValueError("Changed full utterance")
            total["covered"] += bool(source)
            total["next"] += answer.split()[:1] == gold.split()[:1]
            total["copy"] += source == gold
            total["oneway"] += answer == gold
            total["gain"] += source != gold and answer == gold
            total["loss"] += source == gold and answer != gold
            if width > 3:
                _, earlier, _, prior = summaries[width - 1][uid]
                total["recovered"] += prior != earlier and answer == gold
                total["spoiled"] += prior == earlier and answer != gold
        print(width, dict(total))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cuts", action="store_true")
    if parser.parse_args().cuts:
        cuts()
    else:
        main()
