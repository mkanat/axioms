"""Match the same descriptive position across visible and unquoted contrasts."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations, product
from sys import intern
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.draw import Used, masks, order

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.reading.draw import Key, Page
    from ai.training.descriptions.checks.reading.inputs import Article

LIMIT = 64


class Place(NamedTuple):
    """One article indexed by a single open position in its published description."""

    page: Article
    token: str
    text: tuple[str, ...]
    words: set[str]

    def at(self, j: int, *, visible: bool) -> bool:
        """Restrict the direct contrast to the precise spelling in the short row."""
        w = self.text[j]
        return w == self.token if visible else w.isalpha()


class Contrast(NamedTuple):
    """A difference with common left and right neighbors in two paragraphs."""

    a: Place
    b: Place
    i: int
    j: int
    left: int
    right: int

    def frame(self) -> tuple[str, str]:
        """Give the two Masses in the contested short position in stable order."""
        return self.a.token, self.b.token

    def span(self) -> int:
        """Count coincident boundaries as in the transfer study."""
        return self.left + self.right

    def rank(self) -> tuple[int, int]:
        """Prefer more confirming positions and a stronger shorter side."""
        return self.span(), min(self.left, self.right)


class Pair(NamedTuple):
    """A direct or unquoted comparison with no repeated page or topic ID."""

    number: int
    name: str
    words: Key
    contrast: Contrast

    def sides(self) -> tuple[Article, Article]:
        """Initialize the displayed orientation separately from this order."""
        return self.contrast.a.page, self.contrast.b.page


def free(
    split: str, rows: Sequence[Article], skip: Sequence[Page]
) -> Iterator[Article]:
    """Remove the single-page panels, control donors and duplicated subjects."""
    ban = {i for p in skip for i in (p.article.page, p.donor)}
    used = Used()
    for r in rows:
        if r.page in ban:
            used.add(r)
    for r in sorted(rows, key=lambda a: order("independent", split, a.page)):
        if r.text and r.label and not used.has(r):
            used.add(r)
            yield r


def places(rows: Iterator[Article]) -> dict[Key, list[Place]]:
    """Group at a single alphabetic position, holding all other words fixed."""
    out: dict[Key, list[Place]] = defaultdict(list)
    for r in rows:
        text = ("", *map(intern, r.text.casefold().split()), "")
        words = set(text)
        for frame, w in masks(r.label):
            if w not in frame:
                out[frame].append(Place(r, w, text, words))
    return out


def surroundings(text: tuple[str, ...], j: int) -> Iterator[Key]:
    """All two-sided patterns containing four positions besides this one."""
    for left in range(1, 4):
        stop = j + 5 - left
        if j >= left and stop <= len(text):
            yield (*text[j - left : j], " ", *text[j + 1 : stop])


def counterpart(a: Place, b: Place, i: int, j: int) -> Contrast:
    """Count successive matching neighbors as far as they continue."""
    x, y = a.text, b.text
    left = 0
    while left < min(i, j) and x[i - 1 - left] == y[j - 1 - left]:
        left += 1
    right = 0
    while (
        i + right + 1 < len(x)
        and j + right + 1 < len(y)
        and x[i + 1 + right] == y[j + 1 + right]
    ):
        right += 1
    c = Contrast(a, b, i, j, left, right)
    return c if a.token < b.token else Contrast(b, a, j, i, left, right)


def available(
    entrants: Sequence[Place], frame: Key, *, visible: bool
) -> list[Contrast]:
    """Keep a witness per combination of contrasting Masses and flank widths."""
    rows = [s for s in entrants if (s.token in s.words) == visible]
    best: dict[tuple[str, str, int, int], Contrast] = {}
    if len({s.token for s in rows}) < 2:
        return []
    groups: dict[tuple[Key, Key], list[tuple[Place, int]]] = defaultdict(list)
    for s in rows:
        # Give both sources precisely the same count of matches of each
        # fixed label token, under the binary presence test.
        presence = tuple(w for w in frame if w and w in s.words)
        for i in range(1, len(s.text) - 1):
            if s.at(i, visible=visible):
                for f in surroundings(s.text, i):
                    groups[(presence, f)].append((s, i))
    for group in groups.values():
        if len(group) < 2 or len({s.token for s, _ in group}) < 2:
            continue
        for (a, i), (b, j) in combinations(group, 2):
            if (
                a.token in b.words
                or b.token in a.words
                or a.token == b.token
                or a.text[i] in b.words
                or b.text[j] in a.words
            ):
                continue
            c = counterpart(a, b, i, j)
            best.setdefault((*c.frame(), c.left, c.right), c)
    return list(best.values())


def matched_rank(pair: tuple[Contrast, Contrast]) -> tuple[int, int, int, int]:
    """Hold both surrounding widths fixed as closely as possible."""
    a, b = pair
    left, right = abs(a.left - b.left), abs(a.right - b.right)
    return (
        -left - right,
        -abs(a.span() - b.span()),
        min(a.span(), b.span()),
        min(a.left, a.right, b.left, b.right),
    )


def match(
    direct: Sequence[Contrast], absent: Sequence[Contrast]
) -> tuple[Contrast, Contrast]:
    """Prefer serving the same two complete labels in the two conditions."""
    by_words: dict[tuple[str, str], list[Contrast]] = defaultdict(list)
    for q in direct:
        by_words[q.frame()].append(q)
    overlap = [a for a in absent if a.frame() in by_words]
    if overlap:
        options = ((d, a) for a in overlap for d in by_words[a.frame()])
    else:

        def representatives(items: Sequence[Contrast]) -> list[Contrast]:
            cells: dict[tuple[int, int], Contrast] = {}
            for item in items:
                cells.setdefault((item.left, item.right), item)
            return list(cells.values())

        options = product(representatives(direct), representatives(absent))
    return max(options, key=matched_rank)


def draw(split: str, rows: Sequence[Article], skip: Sequence[Page]) -> list[Pair]:
    """Take one pair of each kind per matched frame, then extra direct frames."""
    index = places(free(split, rows, skip))
    frames = sorted(
        (f for f, v in index.items() if len({p.token for p in v}) > 1),
        key=lambda f: order("frames", split, *f),
    )
    taken: set[int] = set()
    active: set[Key] = set()
    out: list[Pair] = []
    for stage in ("matched", "additional"):
        count = 0
        for frame in frames:
            if count == LIMIT:
                break
            if frame in active:
                continue
            candidates = [p for p in index[frame] if p.page.page not in taken]
            absent = (
                available(candidates, frame, visible=False)
                if stage == "matched"
                else []
            )
            if stage == "matched" and not absent:
                continue
            direct = available(candidates, frame, visible=True)
            if not direct:
                continue
            if stage == "matched":
                x, y = match(direct, absent)
                choices = [("visible", x), ("absent", y)]
            else:
                x = max(direct, key=Contrast.rank)
                if x.span() < 6:
                    continue
                choices = [("additional", x)]
            active.add(frame)
            for name, c in choices:
                item = Pair(len(out), name, frame, c)
                out.append(item)
                taken.update(a.page for a in item.sides())
            count += 1
    return out
