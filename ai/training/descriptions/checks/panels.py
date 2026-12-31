"""Define comparable question groups without consulting a generated answer."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.inventory import Found, Record
    from ai.training.descriptions.checks.ledger import Page


def relation(page: Page, *, local: bool) -> str:
    """Place every requested occurrence, preserving multiplicity."""
    a, b = page.paragraph, page.label
    if local:
        return "contiguous"
    it = iter(a)
    if all(w in it for w in b):
        return "in_order"
    if Counter(b) <= Counter(a):
        return "reordered"
    if set(b).issubset(a):
        return "reused"
    return "new_mass"


def width(n: int) -> str:
    """Set separate labels for the shortest phrases."""
    if n <= 3:
        return f"length_{n}"
    return "length_4_6" if n <= 6 else "length_7_up"


def frequency(n: int) -> str:
    """Count equal complete descriptions in training."""
    if not n:
        return "unseen_label"
    if n == 1:
        return "once"
    if n <= 9:
        return "2_to_9"
    if n <= 99:
        return "10_to_99"
    return "hundred_up"


class Roster(NamedTuple):
    """The same questions are available to each writer."""

    page: Page
    record: Record
    labels: tuple[str, ...]


def article(p: Page, r: Record) -> Iterator[str]:
    """Keep the eligibility and all exposures visible in the counts."""
    if p.label:
        yield "all_labels"
    if not p.paired():
        yield "no_prose" if p.label else ("no_reference" if p.paragraph else "neither")
        return
    y = p.label
    w = r.whole
    yield "paired"
    yield p.shared
    yield "untouched" if p.status == "present" else "removed_markup"
    if len(y) >= 6:
        yield "long"
    yield width(len(y))
    yield frequency(w.train_description)
    yield relation(p, local=bool(w.local))
    if not r.top:
        yield "except_ten"
    if not any(word.isalpha() and word in p.paragraph for word in y):
        yield "no_alphabetic_overlap"
    if not w.inside_description:
        yield "outside_labels"
    if not w.prose:
        yield "outside_train_prose"
    if not w.local:
        yield "outside_prompt"
    if not w.train_description and not w.local:
        yield "unseen_label_outside_prompt"
    if w.fresh():
        yield from assemblies(p, r)


def assemblies(p: Page, r: Record) -> Iterator[str]:
    """Test finer conditions only among previously unavailable whole answers."""
    y = p.label
    yield "new"
    if not r.parts.pieces:
        yield "impossible_from_pieces"
    elif r.parts.pieces == 2:
        yield "two_pieces"
    else:
        yield "three_or_more_pieces"
    if r.parts.absent_pair:
        yield "missing_pair"
    if r.parts.absent_letter:
        yield "missing_character"
    if p.shared == "clear":
        yield "new_clear"
        if p.status == "present" and len(y) >= 3 and all(s.isalpha() for s in y):
            yield "new_clear_three_words"


def roster(pages: Sequence[Page], records: Sequence[Record]) -> list[Roster]:
    """Use the first occurrence of each distinct answer as another check."""
    seen: set[Words] = set()
    out = []
    for p, r in zip(pages, records, strict=True):
        groups = list(article(p, r))
        if p.paired() and p.label not in seen:
            groups.append("first_form")
            seen.add(p.label)
        out.append(Roster(p, r, tuple(groups)))
    return out


def cuts(r: Roster, k: int, tail: Found) -> Iterator[str]:
    """Separate cases ending now from those needing new material."""
    if not r.page.paired():
        return
    n = len(r.page.label) - k
    yield "cut_1" if k == 1 else "cut_2" if k == 2 else "cut_3_up"
    if not n:
        yield "terminal"
        return
    yield "nonterminal"
    if r.record.whole.fresh():
        yield "new_nonterminal"
    if tail.fresh():
        yield "new_remainder"
        if n >= 2:
            yield "new_remainder_two_up"
            if r.record.whole.fresh():
                yield "new_both_two_up"
            if r.page.shared == "clear":
                yield "new_remainder_two_up_clear"
