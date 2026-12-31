"""Recover each earlier phrase directly from the text, then vote with tuple splices."""

from __future__ import annotations

from collections import Counter
from itertools import takewhile
from operator import eq
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

type Words = tuple[int, ...]
type Rank = tuple[int, int]
FILL = (0,) * 6
PAIR = Struct("<6I4B")
DECISION = Struct("<6I4B21I")
RULES = ("joined", "columns", "ends", "all", "all_columns", "minimal", "inherited")


class Pair(NamedTuple):
    """One qualifying earlier phrase and a placement in the supplied text."""

    request: int
    origin: int
    x: int
    y: int
    left: int
    right: int
    w: int
    v: int
    h: int
    flags: int


class Site(NamedTuple):
    """Training paragraph before and after a suffix match ending at origin."""

    request: int
    origin: int
    prior: Words
    following: Words
    start: int


class Vocabulary(NamedTuple):
    """Independent spelling checks on the two endpoints and the complete phrase."""

    alpha: bytes
    rare: bytes

    def valid(self, phrase: Words) -> bool:
        """Require one to five words ending and starting with letters and one distinctive Mass."""
        return bool(
            phrase
            and self.alpha[phrase[0]]
            and self.alpha[phrase[-1]]
            and any(self.rare[k] for k in phrase)
        )


def positions(row: Words, w: int) -> Iterator[int]:
    """Enumerate each positive or zero index with the required token."""
    i = 0
    while True:
        try:
            i = row.index(w, i)
        except ValueError:
            return
        yield i
        i += 1


def returns(vocab: Vocabulary, d: Site) -> Iterator[tuple[int, int, Words]]:
    """Try each of six offsets and each width at every earlier matching start."""
    for h, word in enumerate(d.following[:6]):
        if not vocab.alpha[word]:
            continue
        for j in positions(d.prior, word):
            maximum = min(5, len(d.prior) - j, len(d.following) - h)
            for width in range(1, maximum + 1):
                phrase = d.following[h : h + width]
                if d.prior[j : j + width] != phrase:
                    break
                if vocab.valid(phrase):
                    yield h, j, phrase


def common(a: Iterable[int], b: Iterable[int]) -> int:
    """Count consecutive agreements up to the first difference or boundary."""
    return sum(1 for _ in takewhile(bool, map(eq, a, b)))


def find(vocab: Vocabulary, recipient: Words, source: Site) -> Iterator[Pair]:
    """Search cut-off texts before the suffix with no tokens from the hidden answer."""
    donor = source.prior
    for h, j, y in returns(vocab, source):
        before = donor[:j]
        after = donor[j + len(y) :]
        origins = positions((0, *recipient), before[-1] if before else 0)
        for i in origins:
            maximum = min(5, len(recipient) - i)
            for w in range(1, maximum + 1):
                rest = recipient[i + w :]
                if rest[:1] != after[:1]:
                    continue
                x = recipient[i : i + w]
                if not vocab.valid(x):
                    continue
                front = recipient[:i]
                left = common(reversed(front), reversed(before))
                right = common(rest, after)
                flags = int(front == before) + 2 * int(rest == after) + 4 * int(x == y)
                yield Pair(
                    source.request,
                    source.origin,
                    i,
                    source.start + j,
                    left,
                    right,
                    w,
                    len(y),
                    h,
                    flags,
                )


def priority(a: Pair, rule: str) -> Rank:
    """Compare at most two facts about a match, apart from tie resolution."""
    if rule == "minimal":
        return (0, 0)
    through = int(rule == "joined" and bool(a.flags & 2))
    return (through, a.left + a.right + int(bool(a.flags & 1)))


def earliest(a: Pair) -> tuple[int, ...]:
    """Prefer early, short returns and then later placements."""
    return a.h, a.w + a.v, a.w, -a.x, -a.y


class Ballot(NamedTuple):
    """One original and one marked proposal at a training origin."""

    pair: Pair
    plain: Words
    key: Words
    ambiguous: bool


def ballot(d: Site, choices: Sequence[Pair], rule: str) -> Ballot:
    """Use negative cells for prompt positions, leaving spelling until after the vote."""
    plain = (*d.following, *FILL)[:6]
    if not choices:
        return Ballot(
            Pair(d.request, d.origin, 0, 0, 0, 0, 0, 0, 6, 0),
            plain,
            plain,
            ambiguous=False,
        )
    best = max(priority(c, rule) for c in choices)
    tied = [c for c in choices if priority(c, rule) == best]
    ambiguous = len({(c.x, c.w, c.v, c.h) for c in tied}) > 1
    p = min(tied, key=earliest)
    key = plain
    if not p.flags & 4:
        cells = tuple(-i - 1 for i in range(p.x, p.x + p.w))
        key = (*d.following[: p.h], *cells, *d.following[p.h + p.v :], *FILL)[:6]
    return Ballot(p, plain, key, ambiguous)


def select(
    ballots: Sequence[Ballot], *, columns: bool, marked: bool
) -> tuple[Ballot, int, bool]:
    """Decide by most frequent complete answer or a sequence of single choices."""
    active = list(ballots)
    tied = False
    fields = [slice(i, i + 1) for i in range(6)] if columns else [slice(0, 6)]
    for field in fields:
        labels = [(b.key if marked else b.plain)[field] for b in active]
        counts = Counter(labels)
        top = max(counts, key=counts.__getitem__)
        tied |= sum(n == counts[top] for n in counts.values()) > 1
        active = [b for b, t in zip(active, labels, strict=True) if t == top]
    return active[0], len(active), tied


def spelled(key: Words, prompt: Words) -> Words:
    """Read every marked position from the supplied opening."""
    return tuple(prompt[-k - 1] if k < 0 else k for k in key)


class Outcome(NamedTuple):
    """Winning origin, provenance flags and each reply on the same observations."""

    pair: Pair
    sites: int
    votes: int
    flags: int
    chosen: Words
    literal: Words
    late: Words

    def pack(self) -> bytes:
        """Encode all fields for a comparison with the writer's output."""
        return DECISION.pack(
            *self.pair,
            self.sites,
            self.votes,
            self.flags,
            *self.chosen,
            *self.literal,
            *self.late,
        )


def outcome(ballots: Sequence[Ballot], prompt: Words, *, columns: bool) -> Outcome:
    """Count both votes on identical observations, then apply the literal winner's own move."""
    literal, _, _ = select(ballots, columns=columns, marked=False)
    selected, votes, tie = select(ballots, columns=columns, marked=True)
    flags = int(min(selected.key) < 0) + 2 * int(tie) + 4 * int(selected.ambiguous)
    return Outcome(
        selected.pair,
        len(ballots),
        votes,
        flags,
        spelled(selected.key, prompt),
        literal.plain,
        spelled(literal.key, prompt),
    )


def decisions(
    sites: Sequence[Site], offers: dict[int, list[Pair]], prompt: Words
) -> dict[str, Outcome]:
    """Preserve all original observations and separately test each restricted set."""
    all_sites = [ballot(d, offers.get(d.origin, []), "joined") for d in sites]
    first, _, _ = select(all_sites, columns=False, marked=False)
    results = {
        "all": outcome(all_sites, prompt, columns=False),
        "all_columns": outcome(all_sites, prompt, columns=True),
        "inherited": outcome([first], prompt, columns=False),
    }
    for rule in ("joined", "ends", "minimal"):
        choices = [
            ballot(d, offers[d.origin], rule) for d in sites if d.origin in offers
        ]
        rank = max(priority(b.pair, rule) for b in choices)
        winners = [b for b in choices if priority(b.pair, rule) == rank]
        results[rule] = outcome(winners, prompt, columns=False)
        if rule == "joined":
            results["columns"] = outcome(winners, prompt, columns=True)
    return results
