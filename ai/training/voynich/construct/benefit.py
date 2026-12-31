"""Independently check unspaced line construction left to right and count harm."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from itertools import accumulate, pairwise
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.voynich.grammar import pieces

from .data import END, PANELS, SOURCE, START, WORK, Text, divide, lines
from .divisions import inventories
from .existing_order import Projection
from .score import RESULTS, frozen, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line, Records
    from .divisions import Inventory
    from .score import Values

type Tally = dict[tuple[str, str, str], Counter[str]]
type Profile = tuple[Fraction, ...]


class Winner(NamedTuple):
    """An independently constructed best path. The final sentinel exceeds all fractions."""

    profile: Profile
    example: Line
    ties: int


class Prefixes:
    """Retain the best prefix ending at each word occurrence, at any word count."""

    def __init__(self, projection: Projection) -> None:
        """Use exact fractions and no ordinal ranks."""
        self.data = projection
        self.cache: dict[tuple[str, str], Fraction] = {}

    def extend(self, state: Winner, w: str) -> Winner:
        """Add a contact, retaining the last sentinel."""
        a = state.example[-1]
        key = self.data.roles.two.key(a, w)
        if key not in self.cache:
            self.cache[key] = self.data.placement(self.data.roles.two, a, w)
        profile = tuple(sorted((*state.profile, self.cache[key])))
        return Winner(profile, (*state.example, w), state.ties)

    @staticmethod
    def choose(best: Winner | None, option: Winner) -> Winner:
        """Resolve a comparison while preserving the whole top tie."""
        if best is None or option.profile > best.profile:
            return option
        if best.profile == option.profile:
            return best._replace(ties=best.ties + option.ties)
        return best

    def construct(self, letters: Line, lexicon: Inventory) -> Winner | None:
        """Index no held words and use no suffixes, lengths or true cuts."""
        frontier: list[dict[str, Winner]] = [{} for _ in range(len(letters) + 1)]
        frontier[0][START] = Winner((Fraction(2),), (START,), 1)
        for i, options in enumerate(frontier):
            if not options:
                continue
            for j in range(i + 1, min(i + lexicon.max_length, len(letters)) + 1):
                w = "".join(letters[i:j])
                if w in lexicon.words:
                    for state in options.values():
                        frontier[j][w] = self.choose(
                            frontier[j].get(w), self.extend(state, w)
                        )
        result = None
        for state in frontier[-1].values():
            result = self.choose(result, self.extend(state, END))
        return result._replace(example=result.example[1:-1]) if result else None


def spans(row: Line) -> set[tuple[int, int]]:
    """Measure intervals on the unchanged stream of EVA units."""
    return set(pairwise(accumulate((len(pieces(w)) for w in row), initial=0)))


def outcomes(
    training: Text, held: Records, work: Path, panel: str, totals: Tally
) -> Iterator[Values]:
    """Score unique winners only. All abstentions remain in the denominator."""
    engine = Prefixes(Projection(training.rows))
    vocab = dict(inventories(training, frozen(work, panel)))
    for r in held:
        seq = pieces("".join(r.line))
        missing = set(r.line) - training.words.keys()
        groups = ["all", "novel" if missing else "known"]
        if r.clear:
            groups.append("clear")
        if len(missing) >= 2:
            groups.append("two-types")
        wins = {}
        for name, lex in vocab.items():
            result = engine.construct(seq, lex)
            ties = result.ties if result else 0
            guess = result.example if result and ties == 1 else ()
            wins[name] = guess == r.line
            for group in groups:
                bucket = totals[(name, "-", group)]
                bucket.update(
                    lines=1,
                    left=int(wins[name]),
                    original=len(r.line),
                    proposed=len(guess),
                    correct=len(spans(r.line) & spans(guess)),
                    answered=int(bool(guess)),
                )
            yield (
                r.name,
                name,
                int(r.clear),
                len(r.line),
                len(missing),
                ties,
                int(wins[name]),
                " ".join(guess),
            )
        for limit in (1000, 10000):
            left = f"strict{limit}"
            for right in ("known", f"frequency{limit}"):
                for group in groups:
                    totals[(left, right, group)].update(
                        lines=1,
                        left=int(wins[left]),
                        right=int(wins[right]),
                        gain=int(wins[left] and not wins[right]),
                        loss=int(wins[right] and not wins[left]),
                        agree=int(wins[left] and wins[right]),
                    )


FIELDS = "lines left right gain loss agree answered correct proposed original"


def evaluate(job: tuple[Path, Path, str]) -> list[Values]:
    """Write individual attributions to the local work directory only."""
    source, work, panel = job
    train, held = divide(source, panel)
    totals: Tally = defaultdict(Counter)
    save(
        work / f"division-{panel}.tsv",
        "name inventory clear words missing ties win guess",
        outcomes(Text(lines(train)), held, work, panel, totals),
    )
    return [
        (panel, *key, *(c[k] for k in FIELDS.split()))
        for key, c in sorted(totals.items())
    ]


def main() -> None:
    """Verify every inventory's number of sole hits against the independent traversal."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, [(args.source, args.work, p) for p in PANELS]))
    with (args.out / "divisions.tsv").open() as file:
        original = {
            (r["panel"], r["list"], r["group"]): int(r["free_unique"])
            for r in csv.DictReader(file, delimiter="\t")
            if r["rule"] == "any"
        }
    for block in blocks:
        for panel, name, other, group, _, wins, *_ in block:
            if (
                other == "-"
                and group != "novel"
                and original[(str(panel), str(name), str(group))] != wins
            ):
                raise ValueError("Independent counts disagree")
    save(
        args.out / "benefit.tsv",
        "panel inventory baseline group " + FIELDS,
        (r for block in blocks for r in block),
    )


if __name__ == "__main__":
    main()
