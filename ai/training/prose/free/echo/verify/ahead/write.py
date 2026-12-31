"""Try a current continuation provisionally and inspect its next eligible replies."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.verify.offers import order
from ai.training.prose.free.echo.verify.paths.run import Draft, extend
from ai.training.prose.free.echo.verify.policy import LIMIT, pairs

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.training.prose.free.echo.verify.audit import Prompt
    from ai.training.prose.free.echo.verify.offers import Offer, Words
    from ai.training.prose.live.engine import Reader

DIRECT = ("combined6", "never", "hold")
LOOK = ("ahead", "strict", "commit", "same_trigger", "length", "repetition")
TAGS = (*DIRECT, *LOOK)


class Placement(NamedTuple):
    """A candidate in the current order, with any newly completed repeat."""

    offer: Offer
    repeats: bool

    @property
    def full(self) -> bool:
        """Require six real positions."""
        return len(self.offer.reply) == 6 and self.offer.reply[-1] != 0

    @property
    def usable(self) -> bool:
        """Require a full interval without a new repeat."""
        return self.full and not self.repeats


class Action(NamedTuple):
    """A commitment and the offers that prompted it."""

    start: int
    original: Placement
    before: Placement
    after: Placement
    warning: Placement | None = None
    witness: Placement | None = None


def current(offers: tuple[Placement, ...], tag: str) -> Placement:
    """Take the first repeat-free offer subject to any prior commitment to End."""
    first = offers[0]
    if tag == "combined6" or (
        tag not in {"never", "strict"} and 0 in first.offer.reply
    ):
        return first
    return next((p for p in offers if not p.repeats), first)


def warn(following: tuple[Placement, ...], tag: str) -> bool:
    """Test only the proposed next ballot, with no reference to its actual author."""
    if tag == "length":
        return not any(p.full for p in following)
    if tag == "repetition":
        return all(p.repeats for p in following)
    return following[0].repeats and not any(p.usable for p in following)


def accepts(placement: Placement, tag: str) -> bool:
    """Require a real proposal to certify a possible continuation."""
    if tag in {"length", "same_trigger"}:
        return placement.full
    if tag == "repetition":
        return bool(placement.offer.reply) and not placement.repeats
    return placement.usable


class Session:
    """Share a computation only for identical visible prefixes at this opening."""

    def __init__(self, lookup: Callable[[Words], tuple[Offer, ...]]) -> None:
        """Retain the ordered proposals at each reached or provisional position."""
        self.lookup = lookup
        self.cache: dict[Words, tuple[Placement, ...]] = {}

    def offers(self, words: Words) -> tuple[Placement, ...]:
        """Test occurrences formed within the proposed continuation only."""
        if words not in self.cache:
            self.cache[words] = tuple(
                Placement(o, repeats=bool(pairs(words, o.reply)))
                for o in self.lookup(words)
            )
        return self.cache[words]

    def choose(self, words: Words, tag: str) -> Action:
        """Look one step ahead only when the current text is still clean."""
        k = len(words)
        options = self.offers(words)
        first = options[0]
        base = current(options, tag)
        simple = Action(k, first, base, base)
        if (
            tag in DIRECT
            or not 6 <= k <= LIMIT - 12
            or not base.usable
            or Draft("open", words).repeat() >= 0
        ):
            return simple
        following = self.offers(words + base.offer.reply)
        if not warn(following, tag):
            return simple
        for candidate in options[options.index(base) + 1 :]:
            if not candidate.usable or candidate.offer.reply == base.offer.reply:
                continue
            for p in self.offers(words + candidate.offer.reply):
                if accepts(p, tag):
                    return Action(k, first, base, candidate, following[0], p)
        return simple._replace(warning=following[0])

    def write(self, tag: str) -> tuple[Draft, list[Action]]:
        """Reopen at the new text or commit a second full reply in one control."""
        if tag not in TAGS:
            raise ValueError(tag)
        log = []
        state = Draft("open", ())
        while state.stop == "open":
            action = self.choose(state.words, tag)
            log.append(action)
            state = extend(state.words, action.after.offer.reply)
            if tag == "commit" and action.witness:
                state = extend(state.words, action.witness.offer.reply)
        return state, log


def live(reader: Reader, q: Prompt) -> Session:
    """Expose only training and the supplied article to the writer."""

    def lookup(words: Words) -> tuple[Offer, ...]:
        e = reader.inspect(q.translate(q.rows[-1] + words))
        return tuple(q.restore(o) for o in order(reader, e, q.prior, len(q.rows[-1])))

    return Session(lookup)
