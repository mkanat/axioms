"""Test the Mobility of exchanged suggestions on independent article pages."""

from __future__ import annotations

import argparse
import random
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from statistics import fmean
from typing import TYPE_CHECKING

from ai.training.alternates.check import RECORD
from ai.training.alternates.common import DATA, LINKS
from ai.training.alternates.heldout import Occurrences, disjoint, repeats
from ai.training.alternates.layout.partners import rows
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.alternates.layout.partners import Quartet

type Sides = tuple[str, str]
type Family = tuple[Quartet, Quartet]
RULES = (
    "following",
    "preceding",
    "added",
    "both",
    "complete",
    "conditioned",
    "issued",
    "conditional_issued",
    "combined",
    "combined_conditioned",
    "supplement",
    "supplement_conditioned",
    "specific_first",
    "combined_issued",
    "combined_conditioned_issued",
    "supplement_issued",
    "supplement_conditioned_issued",
    "specific_first_issued",
)


def winner(counter: Counter[str]) -> str | None:
    """Write only the single most frequently observed alphabetic word."""
    best = counter.most_common(2)
    if not best or (len(best) > 1 and best[0][1] == best[1][1]):
        return None
    return best[0][0]


class Profile:
    """Observed positions around one spelling in 32 separate training articles."""

    def __init__(self, samples: Iterable[Sides]) -> None:
        """Record a two-origin comparison and the two individual columns."""
        self.left: set[str] = set()
        self.right: Counter[str] = Counter()
        paired: dict[str, Counter[str]] = defaultdict(Counter)
        for lword, rword in samples:
            if lword:
                self.left.add(lword)
            if rword:
                self.right[rword] += 1
                if lword:
                    paired[lword][rword] += 1
        self.pairs = {
            (lword, rword) for lword, possible in paired.items() for rword in possible
        }
        self.answer = winner(self.right)
        self.conditioned = {k: winner(counts) for k, counts in paired.items()}

    def answers(self, own: Profile, near: Sides) -> tuple[bool, ...]:
        """Give no credit to nonalphabetic words, missing positions or abstentions."""
        left, right = near
        seen = right in self.right
        return (
            seen,
            right in self.left,
            seen and right not in own.right,
            near in self.pairs,
            self.answer == right,
            self.conditioned.get(left) == right,
        )


def training(blocks: list[Family]) -> dict[int, list[Sides]]:
    """Draw 32 nonjoint pages in every case without reading reference labels."""
    wanted: set[int] = set()
    selected: dict[int, list[tuple[int, int]]] = defaultdict(list)
    with (DATA / "sample").open("rb") as f:
        for block, masks in blocks:
            for x, skip in zip(block, masks, strict=True):
                f.seek(x * 64 * RECORD.size)
                available = [
                    (r[4], r[5])
                    for i, r in enumerate(RECORD.iter_unpack(f.read(64 * RECORD.size)))
                    if not skip & (1 << i)
                ]
                rng = random.Random(x + 2031)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Fixed sample.
                selected[x] = rng.sample(available, 32)
                wanted.update(w for pair in selected[x] for w in pair)
    with (DATA / "words").open(encoding="utf-8") as f:
        names = {i: w.rstrip("\n") for i, w in enumerate(f) if i in wanted}
    return {
        x: [(names[a], names[b]) for a, b in positions]
        for x, positions in selected.items()
    }


def heldout(split: str, membership: dict[int, int]) -> Iterator[tuple[int, Sides]]:
    """Keep the first eligible use on a page. Inspect even repeated rows for co-use."""
    locate = Occurrences(registry(), membership)
    skip = repeats(split)
    with (
        (LINKS / f"{split}.ids").open(encoding="ascii") as ids,
        (LINKS / f"{split}.txt").open(encoding="utf-8") as text,
    ):
        incoming = enumerate(zip(ids, text, strict=True))
        for _, lines in groupby(incoming, key=lambda item: item[1][0]):
            first: dict[int, Sides] = {}
            present: dict[int, set[int]] = defaultdict(set)
            for row, (_, line) in lines:
                tokens = line.split()
                for u, i, stop in locate.locate(tokens):
                    present[membership[u]].add(u)
                    if row not in skip and u not in first:
                        first[u] = (
                            tokens[i - 1] if i else "",
                            tokens[stop] if stop < len(tokens) else "",
                        )
            for u, positions in first.items():
                if len(present[membership[u]]) == 1:
                    yield u, positions


def cleaned(positions: Iterable[Sides], excluded: set[str]) -> Iterator[Sides]:
    """Suppress all pieces of any candidate equally in training and scoring."""
    for a, b in positions:
        yield (
            a if a.isalpha() and a.casefold() not in excluded else "",
            b if b.isalpha() and b.casefold() not in excluded else "",
        )


def rates(
    own: Profile, donor: Profile, merged: Profile, positions: list[Sides]
) -> tuple[Fraction, ...]:
    """Average across pages within a spelling before combining spellings."""
    responses = []
    for left, right in positions:
        alternative = donor.conditioned.get(left)
        preferred = own.conditioned.get(left)
        specific = preferred or alternative or own.answer or donor.answer
        responses.append(
            (
                *donor.answers(own, (left, right)),
                donor.answer is not None,
                alternative is not None,
                merged.answer == right,
                merged.conditioned.get(left) == right,
                (own.answer or donor.answer) == right,
                (preferred or alternative) == right,
                specific == right,
                merged.answer is not None,
                merged.conditioned.get(left) is not None,
                (own.answer or donor.answer) is not None,
                (preferred or alternative) is not None,
                specific is not None,
            )
        )
    return tuple(
        Fraction(sum(values), len(positions)) for values in zip(*responses, strict=True)
    )


def compare(
    block: Quartet,
    source: dict[int, list[Sides]],
    outcomes: dict[int, list[Sides]],
    excluded: set[str],
) -> dict[str, list[Fraction]]:
    """Use each form once as recipient, as partner and as swapped control."""
    sets = [list(cleaned(source[x], excluded)) for x in block]
    profiles = [Profile(positions) for positions in sets]
    result = {}
    for name, mask in (("own", 0), ("partner", 1), ("swapped", 3)):
        per_term = [
            rates(
                profiles[i],
                profiles[i ^ mask],
                Profile(sets[i] + sets[i ^ mask]) if mask else profiles[i],
                list(cleaned(outcomes[x], excluded)),
            )
            for i, x in enumerate(block)
        ]
        result[name] = [
            sum(values, Fraction()) / 4 for values in zip(*per_term, strict=True)
        ]
    return result


def report(records: list[dict[str, list[Fraction]]]) -> None:
    """Count quartets favouring each side alongside equal-weight percentages."""
    print(
        "metric quartets own partner swapped wins ties losses over_own ties below_own"
    )
    for i, rule in enumerate(RULES):
        means = [
            round(100 * fmean(r[method][i] for r in records), 4)
            for method in ("own", "partner", "swapped")
        ]
        delta = [r["partner"][i] - r["swapped"][i] for r in records]
        change = [r["partner"][i] - r["own"][i] for r in records]
        print(
            rule,
            len(delta),
            *means,
            *(
                score
                for v in (delta, change)
                for score in (
                    sum(d > 0 for d in v),
                    sum(d == 0 for d in v),
                    sum(d < 0 for d in v),
                )
            ),
        )


def run(split: str) -> None:
    """Require at least one isolated scoring page for every spelling in the quartet."""
    disjoint(split)
    blocks = list(rows())
    source = training(blocks)
    forms = registry()
    membership = {u: i for i, (block, _) in enumerate(blocks) for u in block}
    if len(membership) != 4 * len(blocks):
        raise ValueError("Repeated spelling across quartets")
    outcomes: dict[int, list[Sides]] = defaultdict(list)
    for u, p in heldout(split, membership):
        outcomes[u].append(p)
    records = []
    pages = 0
    for block, _ in blocks:
        if not all(x in outcomes for x in block):
            continue
        excluded = {w for x in block for w in forms[x].text.casefold().split()}
        records.append(compare(block, source, outcomes, excluded))
        pages += sum(len(outcomes[x]) for x in block)
    print(
        len(blocks), "training quartets", len(records), "complete", pages, "page uses"
    )
    report(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
