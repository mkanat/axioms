"""Complete one opening using earlier paragraphs and a supplied training reply."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Sequence

FALLBACK = "one"
RULE = "match"
SIX_FALLBACK = "one"
SIX_RULE = "near"
HORIZON = 6
MISSING = 2**32 - 1


class Decision(NamedTuple):
    """A padded reply and its origin. Empty reply means abstention."""

    reply: tuple[int, ...]
    source: str
    width: int
    paragraph: int | None
    position: int | None
    witnesses: int | None


class Site(NamedTuple):
    """One occurrence, in article order, of a proposed left alignment."""

    paragraph: int
    position: int
    words: tuple[int, ...]


def _ballot(
    prefix: Sequence[int], earlier: Sequence[Sequence[int]]
) -> tuple[int, list[Site]]:
    width = 0
    sites: list[Site] = []
    for r, words in enumerate((*earlier, prefix)):
        if not words or any(x <= 0 or x >= MISSING for x in words):
            raise ValueError(
                "Supply nonempty paragraphs of positive integer Masses without End"
            )
        stop = len(words) - (HORIZON if r == len(earlier) else 0)
        for p in range(stop):
            if words[p] != prefix[-1]:
                continue
            w = 1
            while w <= p and w < len(prefix) and words[p - w] == prefix[-1 - w]:
                w += 1
            if w < width:
                continue
            if w > width:
                width = w
                sites.clear()
            future = tuple(words[p + 1 : p + 1 + HORIZON])
            sites.append(Site(r, p, future + (0,) * (HORIZON - len(future))))
    return width, sites


def _use(rule: str, w: int, width: int, sites: list[Site]) -> bool:
    if w > width:
        return True
    near = w >= 2 and w + 1 >= width
    if rule == "strong":
        first = max(Counter(s.words[0] for s in sites).values())
        return near and first >= 2 and 2 * first > len(sites)
    return {
        "match": w == width,
        "longer": False,
        "pair": w == width and w >= 2,
        "near": near,
        "multiple": near and len({s.paragraph for s in sites}) >= 2,
    }[rule]


def _winner(sites: list[Site], *, whole: bool) -> Site:
    if whole:
        choice, _ = Counter(s.words for s in sites).most_common(1)[0]
        return next(s for s in sites if s.words == choice)
    live = sites
    for i in range(HORIZON):
        votes = Counter(s.words[i] for s in live)
        # Counter retains the earliest occurrence when counts tie.
        x, _ = votes.most_common(1)[0]
        live = [s for s in live if s.words[i] == x]
        if not x or len(live) == 1:
            break
    return live[0]


def _training(width: int, reply: Sequence[int]) -> Decision:
    given = tuple(reply)
    if not given or given == (MISSING,) * HORIZON:
        if width:
            raise ValueError("Abstention needs width zero")
        return Decision((), "abstain", 0, None, None, None)
    if not width or len(given) > HORIZON or any(x < 0 or x >= MISSING for x in given):
        raise ValueError("Invalid training reply")
    if 0 in given and any(given[given.index(0) :]):
        raise ValueError("A reply cannot continue after End")
    return Decision(
        given + (0,) * (HORIZON - len(given)), "training", width, None, None, None
    )


def complete(
    prefix: Sequence[int],
    earlier: Sequence[Sequence[int]],
    width: int,
    reply: Sequence[int],
    *,
    whole: bool = False,
) -> Decision:
    """Combine visible article IDs with the supplied training reply.

    Use the FALLBACK column ballot by default. To compare whole replies,
    supply the SIX_FALLBACK whole ballot and set whole=True.

    Supply earlier paragraphs oldest first, without End. The training width is
    the number of matched positions. Use an empty reply for abstention or [0]
    for immediate End. The returned .reply has six IDs padded by zero, or is
    empty on abstention. For an article witness, .paragraph and .position are
    zero-based and identify the last matched Mass. The prefix is paragraph
    len(earlier). No lookup or corpus file is required.
    """
    if not prefix or not 0 <= width <= len(prefix):
        raise ValueError("Invalid prefix or training width")
    original = _training(width, reply)
    w, sites = _ballot(prefix, earlier)
    if not sites or not _use(SIX_RULE if whole else RULE, w, width, sites):
        return original
    winner = _winner(sites, whole=whole)
    source = "prefix" if winner.paragraph == len(earlier) else "earlier"
    return Decision(
        winner.words, source, w, winner.paragraph, winner.position, len(sites)
    )
