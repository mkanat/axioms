"""Measure how many abbreviation completions go beyond direct observations."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.name_endings.forms import OUT, SOURCE
from ai.training.name_endings.letters import rotate
from ai.training.name_endings.report import read_results
from ai.training.name_endings.run import LIMIT

if TYPE_CHECKING:
    from ai.training.name_endings.report import Case


def read_letters(split: str, limit: int) -> list[Case]:
    """Verify that the original prefixes match the supplied clues exactly."""
    guesses = OUT / f"{split}.proposals"
    print("Clue predictions", sha256(guesses.read_bytes()).hexdigest())
    original = [r for r in read_results(OUT, split, limit) if r.kind == "letters"]
    cases = []
    with (
        (OUT / f"{split}.letters").open(encoding="utf-8") as prompts,
        guesses.open(encoding="utf-8") as results,
    ):
        header = next(results).split()
        for recorded, answer, row in zip(prompts, results, original, strict=True):
            text, letters = recorded.strip().split("\t")
            if row.info != letters or tuple(text.casefold().split()) != row.prefix:
                raise ValueError("Prompt or clue changed")
            proposals = {
                k: tuple(v.split())
                for k, v in zip(header, answer.rstrip("\n").split("\t"), strict=True)
            }
            proposals["no_clue"] = row.choices["joint"]
            cases.append(row._replace(choices=proposals))
    return cases


def assess(rows: list[Case], index: Index) -> None:
    """Classify exact text, direct abbreviation, and distinct questions."""
    counts: Counter[tuple[str, str]] = Counter()
    answered: Counter[str] = Counter()
    evidence: set[tuple[str, ...]] = set()
    for row in rows:
        target = (row.head, *row.tail)
        reference = index.encode(target)
        pair = index.contains([*reference, *index.encode(["(", row.info, ")"])])
        available = index.contains(reference)
        prior = target in evidence
        evidence.add(target)
        flags = {
            "all": True,
            "distinct": not prior,
            "reordered": rotate(row.info) != row.info,
            "no_pair": not pair,
            "text_only": not pair and available,
            "novel": not available,
            "unavailable": min(reference) < 1,
            "uncopied_prefix": not index.contains(
                [*index.encode(row.prefix[-4:]), *reference[1:]]
            ),
            "no_pair_distinct": not pair and not prior,
            "reordered_no_pair": not pair and rotate(row.info) != row.info,
        }
        for key, include in flags.items():
            if not include:
                continue
            counts[(key, "n")] += 1
            for method, proposal in row.choices.items():
                counts[(key, method)] += row.tail == proposal
        for method, proposal in row.choices.items():
            answered[method] += bool(proposal)
        joint = row.choices["joint"]
        if joint and not row.choices["full"] and joint == row.tail:
            print("assembled", row.page, row.info, available, " ".join(target))
        if joint and not row.choices["full"]:
            counts[("added", "n")] += 1
            counts[("added", "hit")] += joint == row.tail
            counts[("added", "novel")] += not index.contains(
                index.encode((row.head, *joint))
            )
    print("Group", "N", *rows[0].choices)
    for key in sorted({k for k, _ in counts if k != "added"}):
        print(key, counts[(key, "n")], *(counts[(key, m)] for m in rows[0].choices))
    print("answered", len(rows), *(answered[m] for m in rows[0].choices))
    print(
        "pieces used, hits, unseen proposals",
        *(counts[("added", k)] for k in ("n", "hit", "novel")),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=LIMIT)
    args = parser.parse_args()
    assess(read_letters(args.split, args.limit), Index(SOURCE / "index"))
