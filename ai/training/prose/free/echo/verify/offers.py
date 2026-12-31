"""Rebuild the order of consideration from the separate upstream measurements."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.prose.live.engine import Evidence, Reader

type Words = tuple[int, ...]
type Rows = tuple[Words, ...]


class Offer(NamedTuple):
    """A continuation, its source and whether it uses a generated position."""

    via: str
    origin: int
    reply: Words
    uses: str = ""


def end(words: Words) -> Words:
    """Stop at the first boundary or truncate after six positions."""
    return words[: min(6, words.index(0) + 1)] if 0 in words else words[:6]


def history(earlier: Rows, current: Words, supplied: int, width: int) -> Offer | None:
    """Enumerate right intervals by growing the shared ending one position at a time."""
    rows = (*earlier, current)
    last = current[-1]
    # Each pair identifies the row and the *first* position of the answer.
    sites = [
        (r, j + 1)
        for r, row in enumerate(rows)
        for j, x in enumerate(row)
        if x == last and (r < len(earlier) or len(current) - j >= 7)
    ]
    if not sites:
        return None
    size = 1
    while size < len(current):
        good = [
            (r, p)
            for r, p in sites
            if p > size and rows[r][p - size - 1] == current[-size - 1]
        ]
        if not good:
            break
        sites = good
        size += 1
    if size <= width and (size == 1 or width - size > 1):
        return None
    values = [end((*rows[r][p : p + 6], 0)) for r, p in sites]
    ballot = Counter(values)
    # max keeps the first site on a tie, including among equivalent answers.
    i = max(range(len(sites)), key=lambda k: ballot[values[k]])
    r, p = sites[i]
    if len(current) >= 6 and values[i] == current[-6:]:
        return None
    if r < len(earlier):
        return Offer("earlier", 0, values[i])
    return Offer("prefix", 0, values[i], "copied" if p + 6 > supplied else "")


def confirmed(e: Evidence, text: memoryview, supplied: int) -> Offer | None:
    """Insert the full earlier X, even when the offer reveals only its start."""
    record = e.ballots.get("one")
    if not record or not record[11] & 1:
        return None
    p, x, y, _, _, w, v, h = record[:8]
    right_edge = tuple(text[y + v : p + 1 - e.one.width])
    right = right_edge == e.prompt[x + w : len(e.prompt) - e.one.width]
    left = y > x and not text[y - x - 1] and tuple(text[y - x : y]) == e.prompt[:x]
    if text[y : y + v] != text[p + 1 + h : p + 1 + h + v] or record[8] != int(
        left
    ) + 2 * int(right):
        raise ValueError("Bad donor or boundary")
    allow = record[33] == 3 or (left and right) or ((left or right) and w == v)
    if int(allow) != record[35]:
        raise ValueError("Bad confirmation")
    if not allow:
        return None
    after = p + 1 + h + v
    proposed = end(
        tuple(text[p + 1 : p + 1 + h])
        + e.prompt[x : x + w]
        + tuple(text[after : after + 6])
    )
    if proposed != end(tuple(record[12:18])):
        raise ValueError("Bad transfer")
    return Offer("confirmed", p, proposed, "moved" if x + w > supplied else "")


def order(
    reader: Reader, e: Evidence, earlier: Rows, supplied: int
) -> tuple[Offer, ...]:
    """Give a turn only to a whole answer changing One, except for the default."""

    def literal(site: int) -> Words:
        return end(tuple(reader.text[site + 1 : site + 7])) if site else ()

    def upstream(name: str) -> Offer:
        d = reader.decide(e, name, earlier)
        return Offer(d.via, d.origin, d.reply)

    p = e.origins["short_one"]
    fallback = Offer("short_one" if p else "abstain", p, literal(p))
    if fallback.reply == (0,):
        return (fallback,)
    base = literal(e.one.whole)
    both = base == literal(e.one.column)
    participants = [
        confirmed(e, reader.text, supplied),
        history(earlier, e.prompt, supplied, e.one.width),
        None if earlier else upstream("opening"),
        upstream("J-rest") if both else None,
        upstream("joint"),
        upstream("J-both") if both else None,
    ]
    choices = [o for o in participants if o is not None and o.reply and o.reply != base]
    if fallback.reply or not choices:
        choices.append(fallback)
    return tuple(choices)
