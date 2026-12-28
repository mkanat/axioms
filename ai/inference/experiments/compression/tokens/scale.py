"""Test whether a lower fraction of necessary judgments permits more deletions."""

from __future__ import annotations

import argparse
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.judgments.words import WORDS
from ai.inference.experiments.compression.tokens.experiment import checkpoint
from ai.inference.experiments.compression.tokens.learn import rows
from ai.inference.experiments.compression.tokens.particular import distribution
from ai.inference.experiments.compression.tokens.reduce import (
    contributions,
    distances,
    mismatches,
    remove_columns,
)

if TYPE_CHECKING:
    from ai.inference.experiments.compression.tokens.basis import Basis
    from ai.inference.experiments.compression.tokens.reduce import Rows

# Extend the original set in order of first occurrence in ai/inference.md.
# Require at least three letters and one leading-space token on all four models.
ADDITIONAL = """
inference from similarity max abstract the space reason alone allow
observer infer certain facts about universe without having know all
them advance let explore what can starting information notation just
reminder means more similar equally both for rest this article
whenever refer individual letters like etc are referring entities also
sometimes say that favors than part between three will start
off talking simplest rules you when have first example take
and ask simple question answers still allowed two others well
only these possibilities now resulting ordering pick one those then
see table answer becomes here automatically third lets introduce some
terminology relationship forbidden previous decisions
"""
EXTENDED = WORDS + tuple(ADDITIONAL.split())


def safe_pairs(data: Rows, basis: Basis) -> set[tuple[int, int]]:
    """Check all two-column deletions, even if neither deletion alone works."""
    terms = contributions(data)
    total = [sum(row) for row in terms]
    candidates = set(combinations(range(len(data[0])), 2))
    # Remove a candidate on its first violated premise. Start with narrow gaps
    # so most of the roughly half a million candidates fail right away.
    for f in sorted(basis.facts, key=lambda f: total[f.second] - total[f.first]):
        gap = total[f.second] - total[f.first]
        lost = [b - a for a, b in zip(terms[f.first], terms[f.second], strict=True)]
        if f.equal:
            candidates = {(i, j) for i, j in candidates if lost[i] + lost[j] == 0}
        else:
            candidates = {(i, j) for i, j in candidates if lost[i] + lost[j] < gap}
        if not candidates:
            break
    return candidates


def _last_question(directory: Path, candidates: list[tuple[int, ...]]) -> None:
    """Check one additional GPT-2 judgment against all remaining candidates."""
    table, ids = checkpoint(directory, ("signific", "somet", "med"))
    if ids != [2216, 1054, 1117]:
        raise ValueError("Expected GPT-2 single-token fragments")
    data = rows(table)
    first, second, _ = distances(data)
    if first >= second:
        raise AssertionError("The original token judgment differs")
    for drop in candidates:
        edited = [[v for k, v in enumerate(row) if k not in drop] for row in data]
        first, second, _ = distances(edited)
        if first <= second:
            raise AssertionError(f"Expected a strict reversal on deleting {drop}")
    print("All remaining deletions reversed a GPT-2 judgment", candidates)


def scaling(directory: Path) -> None:
    """Check nested token sets and test the 15-token deletion on the larger sets."""
    table, _ = checkpoint(directory, EXTENDED)
    data = rows(table)
    kept = ()
    for n in (4, 8, 15, 30, 60, 120):
        result = remove_columns(data[:n])
        pairs = safe_pairs(data[:n], result.basis) if n >= len(WORDS) else set()
        if n == len(WORDS):
            kept = result.kept
        changed = 0
        if n > len(WORDS):
            projected = [[r[k] for k in kept] for r in data[:n]]
            changed = mismatches(n, distances(data[:n]), distances(projected))
        print(
            directory.name,
            n,
            n * (n - 1) * (n - 2) // 2,
            len(result.basis.facts),
            len(result.single),
            len(pairs) if n >= len(WORDS) else "-",
            sum(not set(pair).intersection(result.single) for pair in pairs)
            if n >= len(WORDS)
            else "-",
            len(result.kept),
            changed if n > len(WORDS) else "-",
            flush=True,
        )
        if n == len(EXTENDED) and (result.single or pairs):
            if directory.name != "gpt2":
                raise AssertionError("Unexpected surviving deletion")
            _last_question(directory, [*((k,) for k in result.single), *sorted(pairs)])


def main() -> None:
    """Report exact measurements for all vocabularies."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument(
        "--particular",
        action="store_true",
        help="Count shortest proofs for each individual judgment",
    )
    args = parser.parse_args()
    torch.set_num_threads(1)
    if args.particular:
        for directory in args.directories:
            table, _ = checkpoint(directory, EXTENDED)
            for n in (len(WORDS), len(EXTENDED)):
                counts, longest = distribution(n, distances(rows(table[:n])))
                pairs = list(combinations(EXTENDED[:n], 2))
                print(
                    directory.name,
                    n,
                    sorted(counts.items()),
                    [pairs[i] for i in longest],
                    flush=True,
                )
        return
    print(
        "model n questions premises singles pairs neither_alone retained errors_from_15"
    )
    for directory in args.directories:
        scaling(directory)


if __name__ == "__main__":
    main()
