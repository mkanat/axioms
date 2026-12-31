"""Reproduce coverage, direct matches and the prospective blind comparisons."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.answers.dialogue import RULES, SOURCES, TEXTS
from ai.training.answers.displays import (
    CONDITIONAL,
    GENERAL,
    SCORES,
    allocate,
    cases,
    panels,
    unique,
)
from ai.training.answers.novelty import RESULTS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.answers.displays import Allocation
    from ai.training.answers.readings import Panel

type Ratings = dict[str, int]


def agreement(target: Path = SCORES, sheets: Allocation | None = None) -> Ratings:
    """Verify that every pair of ratings names precisely one of the displays."""
    replies = target.read_text(encoding="utf-8").splitlines()
    levels = {
        key: (int(a), int(b)) for key, a, b in (line.split("\t") for line in replies)
    }
    expected = {
        item.code() for sheet in (sheets or allocate()).values() for item in sheet
    }
    if (
        set(levels) != expected
        or len(replies) != len(expected)
        or any(r not in range(5) for pair in levels.values() for r in pair)
    ):
        raise ValueError("Unexpected score sheet")
    print("agreement", len(expected), sum(a == b for a, b in levels.values()))
    for cut in (2, 3, 4):
        print(cut, sum((a >= cut) == (b >= cut) for a, b in levels.values()))
    return {k: min(pair) for k, pair in levels.items()}


def counts(corpus: str, split: str, source: str) -> None:
    """Report row denominators and distinguish coverage from exact completion."""
    pairs = list(cases(corpus, split, source))
    print(
        split,
        source,
        corpus,
        len(pairs),
        "distinct",
        len({c.record["question"] for c in pairs}),
        "origins",
        len({c.record["source"] for c in pairs}),
        "question absent",
        sum(c.record["new_question"] for c in pairs),
        "absent in exchanges",
        sum(c.record["new_exchange_question"] for c in pairs),
        "stages",
        sorted(Counter(c.record["stage"] for c in pairs).items()),
    )
    for method in RULES:
        selected = [c for c in pairs if method in c.record["choices"]]
        answers = [c.record["choices"][method] for c in selected]
        checks = [(a, c.recorded) for a, c in zip(answers, selected, strict=True)]
        print(
            method,
            len(selected),
            "different",
            len(set(answers)),
            "new",
            sum(method in c.record["new_answers"] for c in selected),
            "both",
            sum(
                c.record["new_question"] and method in c.record["new_answers"]
                for c in selected
            ),
            "first",
            sum(a.split()[0] == b.split()[0] for a, b in checks),
            "complete",
            sum(a == b for a, b in checks),
            "modal",
            Counter(answers).most_common(1),
        )


def tally(name: str, panel: Panel, methods: tuple[str, ...], scores: Ratings) -> None:
    """Count both readings at or above each level, including abstentions as misses."""
    print(name, len(panel))
    outcomes = {}
    for m in methods:
        ratings = [scores[g[m].code()] if m in g else -1 for g in panel.values()]
        outcomes[m] = ratings
        print(m, *(sum(r >= cut for r in ratings) for cut in range(5)))
    for other in methods[1:]:
        pairs = list(zip(outcomes[methods[0]], outcomes[other], strict=True))
        print(
            methods[0],
            other,
            "gained/lost",
            *(
                (
                    sum(a >= cut > b for a, b in pairs),
                    sum(a < cut <= b for a, b in pairs),
                )
                for cut in (2, 3, 4)
            ),
        )


def compare(corpus: str, scores: Ratings, *, details: bool) -> None:
    """Separate all ordered questions, the supported subset and the interventions."""
    general, trusted = panels(corpus)
    rows = {item.record["question"]: item.record for item in unique(corpus)}
    tally(f"{corpus} general", general, GENERAL, scores)
    tally(f"{corpus} trusted", trusted, CONDITIONAL, scores)
    fresh = {
        int(row): (q == "1", a == "1")
        for text, row, q, a in (
            line.split("\t")
            for line in RESULTS.read_text(encoding="utf-8").splitlines()
        )
        if text == corpus
    }
    if set(fresh) != {rows[q]["row"] for q in trusted}:
        raise ValueError("Punctuation audit does not describe these questions")
    subsets = {
        "changed": [q for q, g in trusted.items() if g["plain"] != g["trusted"]],
        "new": [q for q in trusted if "trusted" in rows[q]["new_answers"]],
        "both": [
            q
            for q in trusted
            if rows[q]["new_question"] and "trusted" in rows[q]["new_answers"]
        ],
        "words": [q for q in trusted if fresh[rows[q]["row"]][1]],
        "words_both": [q for q in trusted if all(fresh[rows[q]["row"]])],
        "new_exchange_question": [
            q for q in trusted if rows[q]["new_exchange_question"]
        ],
        "not_sampled": [q for q in trusted if q not in general],
    }
    for name, questions in subsets.items():
        methods = CONDITIONAL if name == "changed" else ("trusted", "common", "copy")
        tally(name, {q: trusted[q] for q in questions}, methods, scores)
    # The fallback and common always agree outside this set. This permits a
    # paired comparison on every unique question without extrapolation.
    print("trusted unique", len(trusted), "of", len(rows))
    print("retained origins", len({rows[q]["source"] for q in trusted}))
    sources = Counter(rows[q]["authors"]["trusted"] for q in trusted)
    print("training exchanges", len(sources), sources.most_common(5))
    print("overlap with general", len(set(general) & set(trusted)))
    if details:
        for q, g in trusted.items():
            row = rows[q]
            print(
                corpus,
                row["source"],
                row["row"],
                row["authors"]["trusted"],
                *map(int, fresh[row["row"]]),
                q,
                *(f"{m} {scores[g[m].code()]} {g[m].answer}" for m in CONDITIONAL),
                sep="\t",
            )


def main() -> None:
    """Report the deterministic counts separately from the blinded judgments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--counts", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--development", action="store_true")
    args = parser.parse_args()
    if args.development:
        for corpus in TEXTS:
            counts(corpus, "dev", "both")
        return
    for source in SOURCES:
        for corpus in TEXTS:
            counts(corpus, "test", source)
    if not args.counts:
        ratings = agreement()
        for corpus in TEXTS:
            compare(corpus, ratings, details=args.details)


if __name__ == "__main__":
    main()
