"""Join already proposed words to the separate outcomes of placement and reference."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.meaning.ledger import (
    EXACT,
    questions,
)
from ai.training.prose.opening.interior.meaning.placement.run import (
    FOLDER,
    records,
)
from ai.training.prose.opening.interior.meaning.report import sets, varied
from ai.training.prose.opening.interior.meaning.run import FOLDER as OLD
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import Text, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.interior.meaning.ledger import Question, Reference
    from ai.training.prose.opening.interior.meaning.placement.run import Offers
    from ai.training.prose.opening.ledger import Tokens


class Candidate(NamedTuple):
    """A donor occurrence, the reply it supplied and the key comparison."""

    v: Reference
    words: Tokens
    same: bool

    def equal_scores(self) -> tuple[int, int]:
        """Hold both the multiset and the centered comparison count fixed."""
        return self.v.mass, self.v.aligned


class Set(NamedTuple):
    """The first ambiguous opportunity, before conditioning on availability of either outcome."""

    relation: str
    q: Question
    eligible: list[Reference]


class Event(NamedTuple):
    """One question with all article representatives and evaluation outcomes."""

    q: Question
    choices: list[Candidate]
    available: bool
    answer: Tokens
    unseen: bool

    def pair(self) -> tuple[list[Candidate], list[Candidate]]:
        """Separate correct and different references after choosing article representatives."""
        return [x for x in self.choices if x.same], [
            x for x in self.choices if not x.same
        ]

    def reciprocal(self, *, six: bool) -> tuple[Candidate, Candidate] | None:
        """Find the earliest positions proposing the correct and an incorrect continuation."""
        right = wrong = None
        k = 6 if six else 1
        if len(self.answer) < k or (six and not self.answer[-1]):
            return None
        for x in self.choices:
            if x.words[:k] == self.answer[:k]:
                right = right or x
            else:
                wrong = wrong or x
            if right and wrong:
                return right, wrong
        return None


def events(file: Path) -> Iterator[Set]:
    """Replicate both main and leaders samples before checking available destinations."""
    seen: dict[str, set[tuple[int, int]]] = defaultdict(set)
    for q, offers in questions(file):
        if not q.flags & EXACT:
            continue
        pos = q.row, q.position
        for relation, eligible in sets(q, offers):
            if not varied(eligible):
                continue
            for leaders in (False, True):
                label = relation + ("_leaders" if leaders else "_main")
                if pos in seen[label]:
                    continue
                choices = [x for x in eligible if x.flags & 1] if leaders else eligible
                if varied(choices):
                    seen[label].add(pos)
                    yield Set(label, q, choices)


def representatives(items: list[Reference]) -> list[Reference]:
    """Use only the earliest occurrence per training article before looking at its key."""
    first: dict[int, Reference] = {}
    for x in items:
        first.setdefault(x.page, x)
    return list(first.values())


def join(offers: Offers, group: Set, answer: Tokens, *, unseen: bool) -> Event:
    """Look up already written proposals, including an earlier End as zero."""
    q = group.q
    if (offers.row, offers.number) != (
        q.row,
        q.number,
    ) or q.position + q.width > offers.cut:
        raise ValueError("Different prompt")
    choices = [
        Candidate(x, offers.words(x.site), x.key == q.key)
        for x in representatives(group.eligible)
    ]
    return Event(
        q, choices, any(x.key == q.key for x in group.eligible), answer, unseen
    )


def outcomes(split: str) -> Iterator[tuple[str, Event]]:
    """Supply the author's actual continuation only to the comparison stage."""
    root, _, _ = directories("full")
    p = root / "prose"
    target = Text(p / split)
    exposure = numbers(p / "overlap" / f"{split}.six")
    stored = records(FOLDER / f"{split}.offers")
    offer = next(stored)
    for group in events(OLD / f"{split}.labels"):
        q = group.q
        while offer.number < q.number:
            offer = next(stored)
        pos = target.starts[q.row] + offer.cut
        stop = target.starts[q.row + 1] - pos - 1
        answer = tuple(target.text[pos : pos + min(6, stop + 1)])
        seen = exposure[q.number]
        if (stop < 6) != (seen == 2**32 - 1) or (stop >= 6 and 0 in answer):
            raise ValueError("Bad reference horizon")
        yield group.relation, join(offer, group, answer, unseen=not seen)
