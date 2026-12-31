"""Continue a new beginning while trying to say what an earlier utterance said."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.linked.continuation import exposure
from ai.training.linked.continuation.movement import Swaps, difference
from ai.training.linked.continuation.panel import Prompt
from ai.training.linked.measure import spelling
from ai.training.rephrase.exchanges import END, START, WIDTH, anchors, read
from ai.training.rephrase.optional import evidence

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.continuation.movement import Move
    from ai.training.linked.questions import Words
    from ai.training.rephrase.exchanges import Exchange

type Score = tuple[Fraction | int, ...]


class Change(NamedTuple):
    """A proposed alignment between different words or Collections."""

    x: Words
    y: Words
    count: int
    coverage: Fraction
    local: int
    uses: int


class Path(NamedTuple):
    """One possible explanation of the visible beginning."""

    ending: Words
    steps: tuple[Change, ...]

    def scores(self, *, local_first: bool = False) -> dict[str, Score]:
        """Keep the same possible alignments, varying only how we select one."""
        full = all(c.x and c.y for c in self.steps)
        count = min(c.count for c in self.steps)
        agreement = min(c.coverage for c in self.steps)
        local = min(c.local for c in self.steps)
        common = min(c.uses for c in self.steps)
        base = (agreement, count)
        anchored = (local, *base)
        main = anchored if local_first else base
        rules: dict[str, Score] = {
            "align": main,
            "coverage": base,
            "count": (count, agreement),
            "uses": (common, count),
            "near": anchored,
        }
        if full:
            rules["required"] = base
        if len(self.steps) == 1:
            rules["once"] = main
        return rules


def shifted(a: Words, p: Words) -> Words:
    """Copy from the end of the longest literal alignment, nearest the given length."""
    width = len(p)

    def score(i: int) -> tuple[int, int]:
        return difference(a[:i][::-1], p[::-1]), -abs(i - width)

    cut = max(range(min(width + WIDTH, len(a)) + 1), key=score)
    return a[cut:]


@lru_cache(maxsize=100_000)
def letters(x: Words, y: Words) -> Fraction:
    """Align letters ignoring word boundaries."""
    return spelling(x, y)


class Catalog:
    """Use two independent tables of observed training configurations."""

    def __init__(self) -> None:
        """Index exchanges in both directions, movements and optional intervals."""
        self.swaps = Swaps.load()
        self.offers: dict[tuple[Words, str], list[Exchange]] = defaultdict(list)
        self.spans: dict[str, dict[Words, int]] = defaultdict(dict)
        for row in read():
            for event in (row, row.flip()):
                self.offers[(event.x, event.y[0])].append(event)
                self.spans[event.x[0]][event.x] = event.first
        self.local: dict[tuple[str, Words, Words, str], int] = {}
        for (left, x, y, right), n in anchors():
            self.local[(left, x, y, right)] = n
            self.local[(left, y, x, right)] = n
        self.insertions = evidence()
        self.uses = exposure.read()
        self.counts: Counter[Words] = Counter()
        for (_, x, _), n in self.insertions.items():
            self.counts[x] += n

    def fit(self, query: Prompt, i: int, j: int) -> Iterator[Change]:
        """Align at the first disagreement, permitting unequal distances to End."""
        a, p = query
        left = p[j - 1] if j else START
        for stop in range(i + 1, min(i + WIDTH, len(a)) + 1):
            x = a[i:stop]
            right = a[stop] if stop < len(a) else END
            for e in self.offers.get((x, p[j]), ()):
                y = e.y
                if y[: len(p) - j] != p[j : j + len(y)]:
                    continue
                share = Fraction(e.frames, e.first + e.second - e.frames)
                count = self.local.get((left, x, y, right), 0)
                yield Change(x, y, e.frames, share, count, e.second)
            n = self.insertions[(left, x, right)]
            if right == p[j] and n and self.counts[x] >= 3:
                yield self.optional(x, n, deletion=True)
        right = a[i] if i < len(a) else END
        for stop in range(j + 1, min(len(p), j + WIDTH) + 1):
            y = p[j:stop]
            n = self.insertions[(left, y, right)]
            if n and self.counts[y] >= 3:
                yield self.optional(y, n, deletion=False)

    def optional(self, part: Words, local: int, *, deletion: bool) -> Change:
        """Use every position between tokens, including both edges, for the empty span."""
        x, y = (part, ()) if deletion else ((), part)
        count = self.counts[part]
        fraction = Fraction(count, self.uses[()] + self.uses[part] - count)
        return Change(x, y, count, fraction, local, self.uses[y])

    def paths(
        self, query: Prompt, i: int = 0, j: int = 0, changes: tuple[Change, ...] = ()
    ) -> Iterator[Path]:
        """Recur only while the observed prefix still needs an explanation."""
        a, p = query
        while i < len(a) and j < len(p) and a[i] == p[j]:
            i += 1
            j += 1
        if j == len(p):
            if changes and any(w[0].isalnum() for w in a[i:]):
                yield Path(a[i:], changes)
            return
        if len(changes) >= 3:
            return
        for step in self.fit(query, i, j):
            after, seen = i + len(step.x), j + len(step.y)
            steps = (*changes, step)
            if seen >= len(p):
                ending = step.y[len(p) - j :] + a[after:]
                if any(w[0].isalnum() for w in ending):
                    yield Path(ending, steps)
            else:
                yield from self.paths(query, after, seen, steps)

    def mass(self, query: Prompt) -> Words:
        """Decouple the changes. Match any inventory span by spelling, then count."""
        a, p = query
        i = difference(a, p)
        if i >= len(p):
            return shifted(a, p)
        choices = []
        for j in range(i + 1, min(i + WIDTH, len(a)) + 1):
            x = a[i:j]
            if x not in self.spans.get(x[0], {}):
                continue
            for y, n in self.spans.get(p[i], {}).items():
                if x[-1] == y[-1]:
                    continue
                proposal = y + a[j:]
                if proposal[: len(p) - i] != p[i:]:
                    continue
                tail = proposal[len(p) - i :]
                if any(w[0].isalnum() for w in tail):
                    choices.append((letters(x, y), n, tail))
        return max(choices)[2] if choices else shifted(a, p)


def movement(query: Prompt, swaps: Swaps) -> dict[str, Move]:
    """Choose between different possible positions of the displaced Collection."""
    a, p = query
    moves = list(swaps.candidates(a, p))
    if not moves:
        return {}
    exact = max(moves, key=lambda m: m.count)
    placed = max(moves, key=lambda m: m.at)
    extent = max(moves, key=lambda m: m.width)
    chosen = {"arbitrary": min(moves, key=lambda m: len(m.left) + len(m.right))}
    if exact.count:
        chosen["exact"] = exact
    if placed.at:
        chosen["position"] = placed
        if a[0] != p[0]:
            chosen["start"] = placed
    if extent.width:
        chosen["width"] = extent
    return chosen


class Result(NamedTuple):
    """Keep alternatives for auditing separately from selected words."""

    guesses: dict[str, Words]
    assignment: Path | None
    moves: dict[str, Move]
    candidates: set[Words]


def continue_from(book: Catalog, query: Prompt) -> Result:
    """Construct full endings using only the supplied Masses and training tables."""
    a, p = query
    default = shifted(a, p)
    guesses = {"copy": a[len(p) :], "shift": default, "mass": book.mass(query)}
    best: dict[str, tuple[Score, Path]] = {}
    candidates: set[Words] = set()
    paths = list(book.paths(query))
    local_first = any(not step.x or not step.y for path in paths for step in path.steps)
    for path in paths:
        candidates.add(path.ending)
        for name, score in path.scores(local_first=local_first).items():
            if name not in best or score > best[name][0]:
                best[name] = (score, path)
    for name in ("align", "coverage", "count", "uses", "near", "required", "once"):
        guesses[name] = best[name][1].ending if name in best else default
    moves = movement(query, book.swaps)
    for m in ("arbitrary", "exact", "position", "start", "width"):
        guesses[m] = moves[m].ending if m in moves else guesses["align"]
    return Result(
        guesses, best["align"][1] if "align" in best else None, moves, candidates
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("prefix")
    args = parser.parse_args()
    prompt = Prompt(
        tuple(tokenize(args.source).casefold().split()),
        tuple(tokenize(args.prefix).casefold().split()),
    )
    result = continue_from(Catalog(), prompt)
    for name, ending in result.guesses.items():
        print(name, *prompt.prefix, "|", *ending)
    print(result.assignment)
    print(result.moves)
