"""Apply observed changes at licensed positions, with explicit alternatives."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.exchange import columns
from ai.training.revisions.reuse.writer import rewrite

if TYPE_CHECKING:
    from ai.training.revisions.reuse.background import Others
    from ai.training.revisions.reuse.exchange import Words
    from ai.training.revisions.reuse.writer import History, Offer

type Replacements = tuple[Words, ...]
type Variants = dict[str, Replacements]


def letters(x: Words) -> str:
    """Collapse spacing and punctuation, retaining exact case-folded alphanumerics."""
    return "".join(c for c in "".join(x).casefold() if c.isalnum())


def common(x: str, y: str) -> int:
    """Count matching positions from both ends without using an interior twice."""
    n = min(len(x), len(y))
    left = 0
    while left < n and x[left] == y[left]:
        left += 1
    right = 0
    while left + right < n and x[-right - 1] == y[-right - 1]:
        right += 1
    return left + right


def alike(x: str, y: str) -> bool:
    """Require agreement on three positions and three quarters of the longer string."""
    k = common(x, y)
    return k >= 3 and 4 * k >= 3 * max(len(x), len(y))


def kind(x: Words, y: Words) -> str:
    """Separate identical letters and spacing from changes of lexical material."""
    if "".join(x) == "".join(y):
        return "spacing"
    if "".join(x).casefold() == "".join(y).casefold():
        return "case"
    a, b = letters(x), letters(y)
    if a == b:
        return "marks"
    if a.isalpha() and b.isalpha():
        return "alphabetic"
    if a.isdigit() and b.isdigit():
        return "numbers"
    return "mixed"


class Prior(NamedTuple):
    """Independent page support for this change and the most frequent alternative."""

    same: int
    total: int
    other: Words


def _one(a: Offer, prior: Prior) -> dict[str, Words]:
    u, v = letters(a.x), letters(a.y)
    form = alike(u, v)
    enough = a.best.same >= 4
    both = a.exclusive and form
    repeat = a.unanimous and a.votes >= 2
    known = prior.same >= 3 and 2 * prior.same > prior.total
    guards = {
        "all": True,
        "gone": a.new_x == 0,
        "exclusive": a.exclusive,
        "unanimous": a.unanimous,
        "repeated": repeat,
        "positions": enough,
        "both_edges": a.best.touch == 2,
        "surface": form,
        "surface_only": both,
        "positions_only": a.exclusive and enough,
        "signed": both and enough,
        "exact_letters": a.exclusive and u == v and bool(u) and enough,
        "without_exclusion": form and enough,
        "five": form and a.best.same >= 5,
        "reflected": both and a.best.flipped >= 4,
        "rotated": both and a.best.shifted >= 4,
        "anywhere": both and a.best.anywhere >= 4,
        "unsigned": both and a.best.unsigned >= 4,
        "touch": both and a.best.touch == 2,
        "union": both and a.observed >= 4,
        "favor_new": form and a.observed >= 4 and a.observed > a.opposed,
        "consensus": a.exclusive and known,
        "extend": (both and enough) or repeat,
    }
    selected = {name: a.y if use else a.x for name, use in guards.items()}
    selected.update(
        earliest=a.first,
        latest=a.latest,
        other_all=prior.other or a.x,
        other_signed=(prior.other or a.x) if both and enough else a.x,
        first=a.x,
    )
    return selected


def _second(
    history: History, given: Words, offers: list[Offer], initial: Replacements
) -> Replacements:
    provisional = rewrite(given, offers, initial)
    shift = 0
    words = []
    for a, choice in zip(offers, initial, strict=True):
        if choice == a.x and a.exclusive and alike(letters(a.x), letters(a.y)):
            context = columns(provisional, a.i + shift, len(choice))
            if history.new.lookup(a.y).support(context) >= 4:
                words.append(a.y)
            else:
                words.append(choice)
        else:
            words.append(choice)
        shift += len(choice) - len(a.x)
    return tuple(words)


class Draft(NamedTuple):
    """All eligible positions and decisions in the old coordinate system."""

    offers: list[Offer]
    independent: list[Prior]
    assignments: Variants


def draft(history: History, row: Words, background: Others) -> Draft:
    """Write before learning the new content of this row."""
    offers = list(history.offers(row))
    choices: dict[str, list[Words]] = defaultdict(list)
    independent = []
    for i, a in enumerate(offers):
        prior = Prior(*background.evidence(a.x, a.y))
        independent.append(prior)
        for label, text in _one(a, prior).items():
            choices[label].append(text)
        if i == 0:
            choices["first"][i] = a.y
    versions = {label: tuple(seq) for label, seq in choices.items()}
    if offers:
        versions["again"] = _second(history, row, offers, versions["union"])
    return Draft(offers, independent, versions)
