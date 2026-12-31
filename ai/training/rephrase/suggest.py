"""Show an exchange, a combined proposal and how strongly each is supported."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.rephrase.compose import Combined
from ai.training.rephrase.optional import slots
from ai.training.rephrase.run import fraction, here

if TYPE_CHECKING:
    from ai.training.rephrase.exchanges import Words
    from ai.training.rephrase.run import Choice


def best(system: Combined, row: Words) -> tuple[Choice | None, Choice | None]:
    """Give the primary choice in each task, even below the reading cutoff."""
    exchange = max(
        (
            here(system.exchange[token], i)
            for i, (_, token, _) in slots(row)
            if token in system.exchange
        ),
        key=fraction,
        default=None,
    )
    combined = max(system.options(row, main=True), key=fraction, default=None)
    return exchange, combined


def describe(row: Words, proposal: Choice | None) -> str:
    """Keep the actual surface tokens and distinguish a weakly supported change."""
    if not proposal:
        return "no observed change"
    _, old, new = proposal.edit
    score = proposal.share
    edit = (" ".join(old) or "∅") + " → " + (" ".join(new) or "∅")
    frames = proposal.frames if old and new else proposal.local
    status = "strong" if score >= 0.125 else "below cutoff"
    return (
        f"{' '.join(proposal.edit.apply(row))}\n"
        f"  {edit}    {frames} shared frames    coverage {score:.4f}    {status}"
    )


def main() -> None:
    """Try a literal utterance against the discovered exchanges."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="+")
    args = parser.parse_args()
    system = Combined()
    for original in args.text:
        row = tuple(tokenize(original).casefold().split())
        exchange, combined = best(system, row)
        print(original)
        print("Exchange", describe(row, exchange))
        print("Combined", describe(row, combined))


if __name__ == "__main__":
    main()
