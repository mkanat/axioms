"""Rebuild signed Collections from paired openings and compare all supported plans."""

from __future__ import annotations

from collections import Counter, defaultdict
from sys import intern
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.audit.inputs import draw

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

TABLES = (
    "A",
    "crossed",
    "move",
    "reverse",
    "order",
    "reveal",
    "fixed",
    "same_position",
)
CONTROLS = ("one", "unlicensed", "no_prefix", "need_prefix")
DESTINATIONS = (-3, -2, -1)
NEIGHBORS = (*range(-6, 0), *range(1, 7))
type Words = tuple[str, ...]
type Term = tuple[int, str]
type Window = tuple[Term, ...]
type Plan = tuple[str | int, ...]


def number(word: str) -> bool:
    """Recognize exactly four ASCII digits."""
    return len(word) == 4 and word.isascii() and word.isdecimal()


def around(text: Words, position: int) -> Window:
    """Leave gaps at boundaries and at every four-digit position."""
    return tuple(
        (d, intern(text[position + d]))
        for d in NEIGHBORS
        if 0 <= position + d < len(text) and not number(text[position + d])
    )


def before(prefix: Words) -> Window:
    """Measure the six visible positions from the end of a four-word answer."""
    tail = prefix[-6:]
    return tuple(
        (d, intern(w)) for d, w in enumerate(tail, -len(tail) - 3) if not number(w)
    )


class Prompt(NamedTuple):
    """Provide all origins without disclosing their values or the chosen pair."""

    prior: Window
    choices: tuple[tuple[int, Window], ...]

    @classmethod
    def read(cls, text: Words, prefix: Words) -> Prompt:
        """Keep repeated and distractor endings alongside the pair under study."""
        return cls(
            before(prefix),
            tuple((i, around(text, i)) for i, w in enumerate(text) if number(w)),
        )


def singletons(text: Words) -> dict[str, int]:
    """Locate unique four-digit spellings in a training opening."""
    locations: dict[str, list[int]] = defaultdict(list)
    for i, w in enumerate(text):
        if number(w):
            locations[w].append(i)
    return {w: ps[0] for w, ps in locations.items() if len(ps) == 1}


def preceding(text: Words, i: int) -> Counter[str]:
    """Mask every digit-bearing word for the earlier six-position B test."""
    return Counter(w for w in text[max(0, i - 6) : i] if not any(map(str.isdigit, w)))


def alignment(
    ordinary: Words, simple: Words, positions: tuple[int, int, int, int]
) -> int | None:
    """Accept only strict, reciprocal preferences from all four origins."""
    i, j, p, q = positions
    a, b = preceding(ordinary, i), preceding(ordinary, j)
    x, y = preceding(simple, p), preceding(simple, q)
    ax, ay, bx, by = ((u & v).total() for u in (a, b) for v in (x, y))
    if ax > ay and by > bx and ax > bx and by > ay:
        return 0
    if ay > ax and bx > by and bx > ax and ay > by:
        return 1
    return None


class Example(NamedTuple):
    """Retain only valid triples and the two possible ordinary windows."""

    row: int
    words: Words
    prior: Window
    sources: tuple[Window, Window]
    actual: int
    inferred: int | None

    def select(self, rule: str) -> Window | None:
        """Apply one training correspondence to the same available evidence."""
        if self.inferred is None:
            return self.sources[1 - self.actual if rule == "crossed" else self.actual]
        if rule in {"A", "crossed"}:
            return None
        if rule == "order":
            return self.sources[0]
        if rule == "reveal":
            return self.sources[self.actual]
        return self.sources[1 - self.inferred if rule == "reverse" else self.inferred]


def examples(
    row: int, ordinary: Words, simple: Words, totals: Counter[str]
) -> Iterator[Example]:
    """Shuffle shared origins, infer B, and discard inadmissible target triples."""
    a, b = singletons(ordinary), singletons(simple)
    shared = a.keys() & b.keys()
    if len(shared) < 2:
        return
    key = f"train.same.{row}"
    chosen = sorted(shared, key=lambda w: draw("training", key, a[w]))[:2]
    i, j = sorted(a[w] for w in chosen)
    p, q = sorted(b[w] for w in chosen)
    vote = None
    if draw("half", key)[-1] & 1:
        totals["B"] += 1
        vote = alignment(ordinary, simple, (i, j, p, q))
        if vote is None:
            return
        totals["admitted"] += 1
        totals["correct"] += int(ordinary[(i, j)[vote]] == simple[p])
    else:
        totals["A"] += 1
    first, second = around(ordinary, i), around(ordinary, j)
    for pos, pair, index in ((p, (first, second), i), (q, (second, first), j)):
        if pos < 3 or any(map(number, simple[pos - 3 : pos])):
            continue
        yield Example(
            row,
            tuple(map(intern, simple[pos - 3 : pos])),
            before(simple[: pos - 3]),
            pair,
            int(ordinary[index] != simple[pos]),
            vote,
        )


def plan(text: Words, window: Window, rule: str) -> Plan:
    """Resolve each spelling by proximity, then absolute and signed offset."""
    if rule == "fixed":
        return text
    actions: list[int | str] = []
    for dest, w in zip(DESTINATIONS, text, strict=True):
        candidates = [
            (abs(d - dest), abs(d), d)
            for d, spelling in window
            if spelling == w and (rule != "same_position" or dest == d)
        ]
        actions.append(min(candidates)[2] if candidates else w)
    return tuple(actions)


class Masks(NamedTuple):
    """Use one bit per plan to track the observations and required source offsets."""

    plans: list[Plan]
    source: dict[Term, int]
    prior: dict[Term, int]
    uses: dict[int, int]


def build(data: list[Example], rule: str) -> Masks:
    """Require a second, distinct article ID unless the rule permits one."""
    groups: dict[Plan, list[tuple[int, tuple[Window, Window]]]] = defaultdict(list)
    for example in data:
        window = example.select(rule)
        if window is not None:
            key = plan(example.words, window, rule)
            groups[key].append((example.row, (window, example.prior)))
    table = Masks([], {}, {}, {})
    for key in sorted(groups, key=lambda k: len(groups[k])):
        examples_for_plan = groups.pop(key)
        if len(examples_for_plan) < 2 and rule != "one":
            continue
        bit = 1 << len(table.plans)
        table.plans.append(key)
        for d in key:
            if isinstance(d, int):
                table.uses[d] = table.uses.get(d, 0) | bit
        for i, column in enumerate((table.source, table.prior)):
            first: dict[Term, int] = {}
            for row, pair in examples_for_plan:
                for term in pair[i]:
                    if rule == "one" or first.setdefault(term, row) != row:
                        column[term] = column.get(term, 0) | bit
    return table


def union(masks: Iterable[int]) -> int:
    """Keep every plan with a witness at any of the given positions."""
    result = 0
    for mask in masks:
        result |= mask
    return result


def strongest(eligible: int, observations: Iterable[int]) -> tuple[int, int]:
    """Return the greatest support and every eligible plan with that support."""
    if not eligible:
        return 0, 0
    # levels[k] contains all plans supported at least k times so far.
    levels = [eligible]
    for mask in observations:
        if not mask:
            continue
        if levels[-1] & mask:
            levels.append(0)
        for k in range(len(levels) - 1, 0, -1):
            levels[k] |= levels[k - 1] & mask
    return len(levels) - 1, levels[-1]


class Choice(NamedTuple):
    """A single answer with all its strongest movement witnesses."""

    status: str
    origin: int
    support: int
    moved: bool
    text: Words
    mixed: bool = False


def choose(table: Masks, prompt: Prompt, rule: str) -> Choice:
    """Compare positions, then coalesce competing plans for the same output."""
    prior = [table.prior.get(t, 0) for t in prompt.prior] if rule != "no_prefix" else []
    winners: dict[tuple[int, Words], set[bool]] = defaultdict(set)
    best = 0
    for origin, window in prompt.choices:
        words = dict(window)
        masks = {d: table.source.get((d, w), 0) for d, w in window}
        allowed = union(masks.values())
        for d, requires in table.uses.items():
            if d not in words:
                allowed &= ~requires
            elif rule != "unlicensed":
                allowed &= ~requires | masks[d]
        if rule == "need_prefix":
            allowed &= union(prior)
        score, top = strongest(allowed, (*masks.values(), *prior))
        if score < best:
            continue
        if score > best:
            winners.clear()
            best = score
        while top and len(winners) < 2:
            i = top.bit_length() - 1
            top ^= 1 << i
            key = table.plans[i]
            phrase = tuple(words[x] if isinstance(x, int) else x for x in key)
            moved = any(
                isinstance(x, int) and x != d
                for x, d in zip(key, DESTINATIONS, strict=True)
            )
            winners[(origin, phrase)].add(moved)
    if len(winners) != 1:
        return Choice("tie" if winners else "pass", -1, best, moved=False, text=())
    (position, phrase), moves = winners.popitem()
    return Choice("ok", position, best, all(moves), phrase, len(moves) > 1)
