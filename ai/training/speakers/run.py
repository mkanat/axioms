"""Complete turns in a later year, or show both continuations of a prompt."""

from __future__ import annotations

import argparse
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.speech.prepare import turns

from .observe import (
    CUTS,
    ENTER,
    KEEP,
    OPENING,
    OUT,
    RETURN,
    SIDES,
    STEPS,
    observe,
    windows,
)
from .report import Trial, endings, openings, scores
from .write import WIDTH, Openings, Prompt, next_column, write

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .observe import Row
    from .write import Options


def prompts(rows: Sequence[Row], at: int) -> list[Prompt]:
    """Only the visible prefix and the speaker to omit reach the writer."""
    return [Prompt(r.person, r.words[:at]) for r in rows]


def same_chamber(train: list[Row], held: list[Row], at: int) -> dict[int, Options]:
    """Repeat the lookup with training and evaluation restricted to one house."""
    local: dict[int, Options] = {}
    for house in ("lords", "commons"):
        subset = [r for r in train if r.chamber == house]
        targets = [r for r in held if r.chamber == house]
        found = next_column(subset, prompts(targets, at))
        local.update((r.row, o) for r, o in zip(targets, found, strict=True))
    return local


def alternate(train: list[Row], held: list[Row], at: int, other: str) -> None:
    """Compare orders with equal identity multiplicities, changing the first group."""

    def select(rows: list[Row]) -> list[Row]:
        # Label the comparison group as side one only inside this control.
        return [
            r._replace(pattern=RETURN) if r.pattern == other else r
            for r in rows
            if r.pattern in {other, ENTER} and len(r.words) > at
        ]

    targets = select(held)
    options = next_column(select(train), prompts(targets, at))
    by_side = {side: [0, 0, 0, 0] for side in SIDES}
    for r, o in zip(targets, options, strict=True):
        counts = by_side[r.pattern]
        counts[0] += 1
        counts[1] += int(o.direct == r.words[at])
        counts[2] += int(o.choose(r.pattern) == r.words[at])
        counts[3] += int(o.returning != o.entering)
    print(
        "Same counts, n pooled split changed-between-sides",
        other,
        *by_side[RETURN],
        ENTER,
        *by_side[ENTER],
    )


def run(part: str) -> None:
    """Use 2015-17 for learning from openings and 2018-20 for writing."""
    OUT.mkdir(exist_ok=True)
    source = observe("train")
    old = [r for r in source if r.date < "2018"]
    recent = [r for r in source if r.date >= "2018"]
    train = [r for r in recent if r.pattern in SIDES]
    both = [r for r in source if r.pattern in SIDES]
    language = Openings(old)
    held = observe(part)
    print("Earlier and later patterns", len(both) - len(train), len(train))
    print("Total main", sum(r.pattern in SIDES for r in held))
    print("allYears refers to 2015-20, restricted to the two patterns")
    for at in CUTS:
        print("Visible positions", at, flush=True)
        rows = [r for r in held if r.pattern in SIDES and len(r.words) > at]
        queries = prompts(rows, at)
        guesses = [
            language.infer(p.words, p.person) if at >= WIDTH + OPENING else ""
            for p in queries
        ]
        built = write(train, queries, [r.pattern for r in rows], guesses)
        full = next_column(both, queries)
        local = same_chamber(train, rows, at)
        sample = [
            Trial(r, g, answer, all_years, local[r.row])
            for r, g, answer, all_years in zip(rows, guesses, built, full, strict=True)
        ]
        path = OUT / f"{part}-{at}.tsv"
        with path.open("w", encoding="utf-8") as stream:
            for trial in sample:
                print(trial.record(), file=stream)
        print("Forecasts", path.name, sha256(path.read_bytes()).hexdigest())
        scores(sample, at)
        for code in ("ABACD", "ABCAD"):
            alternate(recent, held, at, code)
    openings(language, old, held)
    endings(held, part)


def demonstrate(prompt: str) -> None:
    """Start from any prompt of one to 24 tokenized Masses."""
    text = tuple(tokenize(prompt).casefold().split())
    if not 0 < len(text) <= KEEP - STEPS:
        raise ValueError(f"Use 1 to {KEEP - STEPS} Masses")
    train = [
        r for r in windows(turns("train")) if r.pattern in SIDES and r.date >= "2018"
    ]
    result = write(train, [Prompt("", text)], [RETURN], [ENTER])[0]
    print("Prompt", *text)
    print("Shared width", result.first.width)
    print("Pooled", *result.direct)
    print(RETURN, *result.ordered)
    print(ENTER, *result.inferred)


def main() -> None:
    """Choose a split or a single prompt explicitly."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--part", choices=("dev", "test"))
    mode.add_argument("--prompt")
    args = parser.parse_args()
    if args.prompt is not None:
        demonstrate(args.prompt)
    else:
        run(args.part)


if __name__ == "__main__":
    main()
