"""Generate the writing assignments and matched exchanges from 2023 alone."""

from __future__ import annotations

import argparse
import random
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA
from ai.training.alternates.reversal.prepare import ROOT
from ai.training.alternates.terms import registry, strict

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.alternates.terms import Term


class Direct(NamedTuple):
    """Counts for the longest spelling, every suffix and the proposed full sequence."""

    openings: int
    any_opening: int
    exact: int
    folded: int
    first: int
    second: int
    count: int
    ties: int


class Answer(NamedTuple):
    """Training-only exchanged order, support, original winner and matched donor."""

    x: int
    y: int
    support: int
    top: int
    swap: int
    direct: Direct


def ordinary(t: Term) -> bool:
    """Exclude acronyms and internal capitals in any word of a Collection."""
    return all(w.islower() or w.istitle() for w in t.text.split())


type Band = tuple[int, bool, bool, int]
type Blocks = dict[tuple[Band, Band, int, int], list[int]]


def band(t: Term) -> Band:
    """Match both members of a pair on width, capitalization and exposure."""
    return len(t.text.split()), t.text[0].isupper(), ordinary(t), t.pages.bit_length()


def groups(a: Answer, forms: list[Term]) -> Iterator[str]:
    """Keep every reversal, then withhold all previous complete forward uses."""
    yield "all"
    if not a.direct.exact:
        yield "new_exact"
    if a.direct.folded:
        yield "seen_folded"
        return
    yield "new"
    x, y = forms[a.x], forms[a.y]
    if not (ordinary(x) and ordinary(y)):
        yield "capitals"
        return
    yield "ordinary"
    if a.swap >= 0:
        yield "matched"
    if x.text.islower() and y.text.islower():
        yield "lowercase"
    if x.text[0].casefold() != y.text[0].casefold():
        yield "different_first"
    letters = x.letters
    if not any(letters[i : i + 2] in y.letters for i in range(len(letters) - 1)):
        yield "no_letter_pairs"
    if set(letters).isdisjoint(y.letters):
        yield "no_letters"
    yield "collection" if " " in y.text else "single"
    yield from exposure(a)


def exposure(a: Answer) -> Iterator[str]:
    """Separate previous openings from evidence in the exchanged order."""
    if a.top:
        yield "each_first"
    if a.support >= 2:
        yield "twice"
    if a.support >= 5:
        yield "five"
    if a.support > a.direct.count:
        yield "more"
    if a.direct.ties == 1:
        yield "literal_unique"
    if not a.direct.openings:
        yield "no_longest_opening"
    if not a.direct.any_opening:
        yield "no_opening"
    elif a.direct.any_opening == 1:
        yield "one_opening"
    else:
        yield "repeated_opening"


def exchange(choices: dict[int, Answer], blocks: Blocks, forms: list[Term]) -> None:
    """Exchange two proposals only if both new pairs still pass the spelling rule."""
    rng = random.Random(41)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Fixed matched exchange.
    for block in blocks.values():
        rng.shuffle(block)
        for i in range(1, len(block), 2):
            x, r = block[i - 1 : i + 1]
            y, z = choices[x].y, choices[r].y
            if (
                len({x, y, r, z}) == 4
                and strict(forms[x], forms[z])
                and strict(forms[r], forms[y])
            ):
                choices[x] = choices[x]._replace(swap=z)
                choices[r] = choices[r]._replace(swap=y)


def build(root: Path = DATA) -> None:
    """Turn the original backwards lookup into a writing proposal."""
    forms = registry(root)
    back = {}
    forward = {}
    with (root / "layout/opposite").open(encoding="ascii") as f:
        for line in f:
            role, x, y, n, m, *_ = map(int, line.split())
            if role:
                back[x] = (y, n, m)
            else:
                forward[x] = y
    choices = {}
    blocks: Blocks = defaultdict(list)
    with (root / "reversal/direct").open(encoding="ascii") as f:
        for line in f:
            x, *values = map(int, line.split())
            d = Direct(*values)
            if x not in back:
                continue
            y, n, m = back[x]
            if d.exact < m or d.folded < d.exact or not strict(forms[x], forms[y]):
                raise ValueError("Invalid directional evidence")
            choices[x] = Answer(x, y, n, int(forward.get(y) == x), -1, d)
            if not d.folded:
                blocks[
                    (band(forms[x]), band(forms[y]), min(d.any_opening, 2), min(n, 3))
                ].append(x)
    if set(choices) != set(back):
        raise ValueError("Missing proposals")
    exchange(choices, blocks, forms)
    counts: Counter[str] = Counter()
    with (root / "reversal/choices").open("w", encoding="ascii") as out:
        for a in choices.values():
            counts.update(groups(a, forms))
            print(*a[:-1], *a.direct, file=out)
    print("group spellings")
    for k, v in sorted(counts.items()):
        print(k, v)


def answers(folder: Path = ROOT) -> dict[int, Answer]:
    """Only precomputed answers can be scored."""
    out = {}
    with (folder / "choices").open(encoding="ascii") as f:
        for line in f:
            x, y, n, m, z, *d = map(int, line.split())
            out[x] = Answer(x, y, n, m, z, Direct(*d))
    return out


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    build()
