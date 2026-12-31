"""Compare positions and controls on exactly the same reference contrasts."""

from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
from statistics import fmean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA
from ai.training.alternates.contrast import load, pairs
from ai.training.alternates.nominate import MODES, RULES
from ai.training.alternates.references import confirmed, mentions
from ai.training.alternates.shared import direct
from ai.training.alternates.terms import registry, strict

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.contrast import Choice, Pair
    from ai.training.alternates.references import Identity
    from ai.training.alternates.shared import Shared
    from ai.training.alternates.terms import Term


CHECKS = (
    *RULES,
    "complete",
    "complete_loose",
    "far",
    "far_loose",
    "letters",
    "letter_pairs",
    "length",
    "pages",
    "tokens",
    "together",
    "paragraph",
)


def doubles(s: str) -> set[str]:
    """Literal adjacent letters after removing spaces and folding case."""
    return {s[i : i + 2] for i in range(len(s) - 1)}


def controls(x: Term, y: Term, joint: Shared) -> tuple[int, ...]:
    """Inspect joint exposure, spelling and the preference for a common Mass."""
    a, b = x.letters, y.letters
    return (
        len(set(a) & set(b)),
        len(doubles(a) & doubles(b)),
        -abs(len(a) - len(b)),
        x.pages + y.pages,
        x.tokens + y.tokens,
        joint.pages,
        joint.rows,
    )


class Evidence(NamedTuple):
    """The same unordered training pair for every method."""

    restricted: bool
    separate: bool
    scores: tuple[int, ...]


def comparisons(split: str, forms: list[Term]) -> dict[Pair, Evidence]:
    """Verify the order of all questions, then add controls to their answers."""
    together = direct(split)
    answer = {}
    with ExitStack() as stack:
        files = [
            stack.enter_context((DATA / f"{split}.{mode}").open(encoding="ascii"))
            for mode in MODES
        ]
        for key, rows in zip(together, zip(*files, strict=True), strict=True):
            x, y = key
            near, complete, far = (list(map(int, row.split())) for row in rows)
            if (
                tuple(near[:2]) != key
                or near[:4] != complete[:4]
                or near[:4] != far[:4]
            ):
                raise ValueError("Misaligned pair tables")
            if strict(forms[x], forms[y]) != near[2]:
                raise ValueError("Inconsistent letter comparison")
            scores = (
                *near[4:],
                *complete[4:6],
                *far[4:6],
                *controls(forms[x], forms[y], together[key]),
            )
            answer[key] = Evidence(bool(near[2]), bool(near[3]), scores)
    return answer


def differences(entries: list[tuple[int, ...]]) -> tuple[int, ...]:
    """Compare both assignments symmetrically. The second anchor has reversed roles."""
    if len(entries) == 2:
        return tuple(a - b for a, b in zip(*entries, strict=True))
    if len(entries) == 4:
        return tuple(a - b - c + d for a, b, c, d in zip(*entries, strict=True))
    raise ValueError("Expected one or two origins")


def matched(x: Term, y: Term) -> bool:
    """Check case, width, length and full-training exposure of both alternatives."""
    return (
        x.text[0].isupper() == y.text[0].isupper()
        and len(x.text.split()) == len(y.text.split())
        and all(
            max(a, b) <= 2 * min(a, b)
            for a, b in (
                (len(x.letters), len(y.letters)),
                (x.pages, y.pages),
                (x.tokens, y.tokens),
            )
        )
    )


def surface(item: Choice, forms: list[Term]) -> Iterator[str]:
    """Check progressively stronger restrictions on observable spellings."""
    if matched(forms[item.positive], forms[item.negative]):
        yield "matched"
    options = [(forms[x].letters, forms[y].letters) for x, y in pairs(item)]
    if all(doubles(x).isdisjoint(doubles(y)) for x, y in options):
        yield "no_letter_pairs"
    if all(set(x).isdisjoint(y) for x, y in options):
        yield "no_letters"


def subsets(
    item: Choice,
    evidence: list[Evidence],
    forms: list[Term],
    labels: dict[int, Identity],
    previous: set[int],
) -> Iterator[str]:
    """Condition on both possible assignments having the same restrictions."""
    yield "all"
    if not all(e.restricted for e in evidence):
        return
    yield "strict"
    yield from surface(item, forms)
    if all(not e.scores[-1] for e in evidence):
        yield "different_paragraphs"
    if all(not e.scores[-2] for e in evidence):
        yield "different_pages"
    if all(len(labels[u].pages) > 1 for u in item if u >= 0):
        yield "repeated"
    if previous and all(
        labels[u].target not in previous for u in (item.positive, item.negative)
    ):
        yield "new_targets"


@dataclass(slots=True)
class Outcome:
    """Retain separate counts for ties and for repeated reference destinations."""

    wins: int = 0
    ties: int = 0
    losses: int = 0
    destinations: dict[Pair, tuple[int, int]] = field(default_factory=dict)

    def add(self, target: Pair, difference: int) -> None:
        """Retain half credit for ties and give each target a separate accounting."""
        self.wins += difference > 0
        self.losses += difference < 0
        self.ties += difference == 0
        credit, n = self.destinations.get(target, (0, 0))
        self.destinations[target] = (
            credit + int(difference >= 0) + int(difference > 0),
            n + 1,
        )

    def report(self) -> tuple[int | float, ...]:
        """Show raw and destination-balanced results."""
        n = self.wins + self.ties + self.losses
        macro = fmean(
            50 * credit / count for credit, count in self.destinations.values()
        )
        return (
            n,
            self.wins,
            self.ties,
            self.losses,
            len(self.destinations),
            round((100 * self.wins + 50 * self.ties) / n, 4),
            round(macro, 4),
        )


def run(split: str) -> None:
    """Show every comparison, preserving original and swapped assignment scores."""
    forms = registry()
    labels = confirmed(split)
    previous = {r.target for r in mentions("dev")} if split == "test" else set()
    data = comparisons(split, forms)
    results: dict[tuple[str, str, str], Outcome] = defaultdict(Outcome)
    for item in load(split):
        evidence = [data[key] for key in pairs(item)]
        if not all(e.separate for e in evidence):
            continue
        target = labels[item.anchor].target
        kind, key = "one", (target, -1)
        if item.second >= 0:
            other = labels[item.second].target
            kind, key = "two", (min(target, other), max(target, other))
        scores = differences([e.scores for e in evidence])
        for group in subsets(item, evidence, forms, labels, previous):
            for rule, delta in zip(CHECKS, scores, strict=True):
                results[(kind, group, rule)].add(key, delta)
    print("origins group method total wins ties losses targets raw balanced")
    for row, result in sorted(results.items()):
        print(*row, *result.report())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
