"""Each new word supplies an origin for the next and may complete a prior exchange."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell.spelling import change, positions

if TYPE_CHECKING:
    from ai.training.revisions.spell.spelling import Rule, Words

HORIZON = 6
SPANS = ((1, 1), (1, 2), (2, 1))


class Site(NamedTuple):
    """Indices always point at the first unobserved token of the continuation."""

    pos: int
    width: int
    beginning: bool
    tied: bool

    @property
    def anchored(self) -> bool:
        """Require a unique winner and agreement through Start or at least two words."""
        return not self.tied and (self.beginning or self.width >= 2)


class Interval(NamedTuple):
    """One earlier difference flanked by agreements at both ends."""

    i: int
    j: int
    left: str
    x: str
    y: str
    right: str


class Prior(NamedTuple):
    """An earlier spelling change, with the moment the required witnesses arrived."""

    observed: int
    a: Interval
    rule: Rule
    at: int


class Motion(NamedTuple):
    """Apply the same spelling change to another eligible position."""

    prior: Prior
    x: str
    y: str
    at: int
    letters: int
    words: int
    mirror: int

    @property
    def same(self) -> bool:
        """Distinguish a returning spelling from the use of another spelling."""
        return self.prior.a.x == self.x


def emit(old: Words, start: int, take: int = 0, y: str = "") -> Words:
    """Copy from the given origin, optionally replacing an initial interval."""
    first = tuple(y.split()) if y else ()
    seek = start + take
    answer = first + old[seek : seek + HORIZON - len(first)]
    return (*answer, "") if len(answer) < HORIZON else answer


def marked(old: Words, i: int, prior: Prior) -> list[Motion]:
    """Get possible changes with signed agreement at two scales."""
    r = prior.rule
    x = " ".join(old[i : i + r.old])
    if i + r.old > len(old):
        return []
    base = positions(prior.a.x, prior.at, r)
    left = old[i - 1] if i else ""
    right = old[i + r.old] if i + r.old < len(old) else ""
    words = int(prior.a.left == left) + int(prior.a.right == right)
    mirror = int(prior.a.left == right) + int(prior.a.right == left)
    if x == prior.a.x:
        return [Motion(prior, x, prior.a.y, prior.at, 4, words, mirror)]
    out = []
    for k in r.locations(x):
        y = r.changes(x, k)
        if y is None:
            continue
        fields = positions(x, k, r)
        letters = sum(
            v is not None and v == w for v, w in zip(fields, base, strict=True)
        )
        out.append(Motion(prior, x, y, k, letters, words, mirror))
    return out


class Cursor:
    """Use an older row and the new words supplied so far. There is no answer stream."""

    __slots__ = ("history", "old", "prefix", "sites", "starts", "widths")

    def __init__(self, old: Words) -> None:
        """Index the earlier paragraph by Mass."""
        self.old = old
        self.starts: dict[str, list[int]] = {}
        for i, word in enumerate(old, 1):
            self.starts.setdefault(word, []).append(i)
        self.widths: dict[int, int] = {}
        self.sites = [Site(0, 0, beginning=True, tied=False)]
        self.prefix: list[str] = []
        self.history: list[Prior] = []

    @property
    def site(self) -> Site:
        """Old position for the coming word, with zero width for no agreement."""
        return self.sites[-1]

    def _site(self, word: str) -> Site:
        cut = len(self.prefix)
        self.widths = {
            i: self.widths.get(i - 1, 0) + 1 for i in self.starts.get(word, ())
        }
        if self.widths.get(cut) == cut:
            return Site(cut, cut, beginning=True, tied=False)
        if not self.widths:
            return Site(0, 0, beginning=False, tied=False)
        width = max(self.widths.values())
        choices = [i for i, w in self.widths.items() if w == width]
        pos = min(choices, key=lambda i: abs(i - cut))
        return Site(pos, width, beginning=False, tied=len(choices) > 1)

    def append(self, word: str) -> list[Interval]:
        """Observe the first instant when two matching right witnesses are visible."""
        if not word:
            raise ValueError("Cannot append End")
        self.prefix.append(word)
        self.sites.append(self._site(word))
        n = len(self.prefix)
        if n < 3 or self.site.width < 2:
            return []
        out = []
        for w, v in SPANS:
            j = n - v - 2
            if j < 0:
                continue
            before = self.sites[j]
            i = before.pos
            if not before.anchored or i + w + 2 > len(self.old):
                continue
            a, b = self.old, self.prefix
            if (
                a[i] == b[j]
                or a[i + w - 1] == b[j + v - 1]
                or a[i + w] != b[-2]
                or a[i + w + 1] != word
            ):
                continue
            event = Interval(
                i,
                j,
                a[i - 1] if i else "",
                " ".join(a[i : i + w]),
                " ".join(b[j : j + v]),
                a[i + w],
            )
            out.append(event)
            found = change(event.x, event.y)
            if found is not None:
                self.history.append(Prior(n, event, *found))
        return out

    def copy(self) -> Words:
        """Copy a candidate from the longest currently observed agreement."""
        p = self.site
        if not (p.width or p.beginning):
            return ()
        return emit(self.old, p.pos)

    def moves(self) -> list[Motion]:
        """Try preceding changes before receiving any further text."""
        site = self.site
        if not self.history or not site.anchored or site.pos == len(self.old):
            return []
        return [
            event
            for source in self.history
            if source.a.i + source.rule.old + 2 <= site.pos
            for event in marked(self.old, site.pos, source)
        ]
