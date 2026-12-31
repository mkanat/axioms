"""Measure exact continuity, partition size, and what remains new across sixes."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.reading.material import SHORT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.prose.free.reading.material import Words
    from ai.training.prose.free.sources.records import Evidence, Row, Trace

WINDOWS = (6, 12, 24, 36)
PAIRS = (
    ("combined6", "literal6"),
    ("combined6", "one6"),
    ("combined6", "history6"),
    ("combined6", "author"),
    ("combined1", "literal1"),
    ("combined1", "one1"),
    ("combined1", "history1"),
    ("combined1", "author"),
    ("combined6", "whole1"),
    ("combined1", "column6"),
    ("combined6", "alone6"),
    ("combined6", "combined1"),
)
FLAGS = "group n method length stop train earlier prefix train6 earlier6 prefix6"


class Table:
    """Group exact integer counts by panel, method and comparison."""

    def __init__(self, keys: str) -> None:
        """Use short, stable field names in the text files."""
        self.keys = keys.split()
        self.data: defaultdict[tuple[str, ...], Counter[str]] = defaultdict(Counter)

    def at(self, *keys: str) -> Counter[str]:
        """Fetch an existing row, or start one at zero."""
        if len(keys) != len(self.keys):
            raise ValueError(("Incomplete heading", self.keys, keys))
        return self.data[keys]

    def write(self, path: Path) -> None:
        """Write the observed columns, including computed zeros, without rounding."""
        cols = dict.fromkeys(k for row in self.data.values() for k in row)
        if cols.keys() & set(self.keys):
            raise ValueError(("Duplicate heading", self.keys, cols))
        with path.open("w", encoding="ascii") as out:
            print(*self.keys, *cols, sep="\t", file=out)
            for keys, row in self.data.items():
                print(*keys, *(row[k] for k in cols), sep="\t", file=out)


class Piece(NamedTuple):
    """Half-open interval of generated positions with a concrete source witness."""

    start: int
    stop: int
    source: str
    site: int


def partition(rows: Evidence, end: int) -> list[Piece] | None:
    """Give a minimum exact partition, or None if even a spelling is absent."""
    out = []
    while end:
        side, widest = max(enumerate(rows[end]), key=lambda item: item[1].width)
        if not widest.width:
            return None
        start = max(end - widest.width, 0)
        out.append(Piece(start, end, "TEP"[side], widest.site))
        end = start
    out.reverse()
    return out


def fixed_flags(r: Row, k: int) -> tuple[int, ...]:
    """Test whether a particular positive-length interval ending here was seen."""
    if k < 1:
        raise ValueError("Supply a nonempty interval")
    return tuple(int(m.width >= k) for m in r)


def flags(out: TextIO, group: str, n: int, method: str, t: Trace) -> None:
    """Export agreed membership fields for joining only after independent reading."""
    length = len(t.answer.words)
    empty = ("", "", "")
    full = fixed_flags(t.rows[-1], length) if length else empty
    head = fixed_flags(t.rows[SHORT], SHORT) if length >= SHORT else empty
    print(group, n, method, length, t.answer.stop, *full, *head, sep="\t", file=out)


def bodies(c: Counter[str], t: Trace, k: int) -> None:
    """Count the presence of a whole real passage and of its initial attachment."""
    c["n"] += 1
    if not k:
        return
    c["bodies"] += 1
    c["words"] += k
    match = t.rows[k]
    initial = t.rows[0].train.width
    final = match.train.width
    c["supported"] += initial > 0
    c["retained"] += bool(initial) and final == k + initial
    c["shortened"] += k < final < k + initial
    c["detached"] += bool(initial) and final == k
    c["lost"] += bool(initial) and final < k
    train, earlier, prefix = fixed_flags(match, k)
    local = earlier or prefix
    c["train"] += train
    c["earlier"] += earlier
    c["prefix"] += prefix
    c["article"] += local
    c["both"] += train and local
    c["outside"] += not (train or local)
    pieces = partition(t.rows, k)
    if pieces is None:
        if t.steps:
            raise ValueError(("Writer has an unavailable spelling", t))
        c["unavailable"] += 1
        return
    c["pieces"] += len(pieces)
    c["two"] += len(pieces) == 2
    c["three"] += len(pieces) == 3
    c["four_plus"] += len(pieces) >= 4


def boundaries(c: Counter[str], t: Trace) -> None:
    """Measure agreement through explicit End, even if immediate."""
    k = len(t.answer.words)
    first = t.rows[0].train.width
    r = t.rows[-1]
    c["n"] += 1
    c["supported"] += first > 0
    c["retained"] += bool(first) and r.train.width == first + k
    c["retained_end"] += bool(first) and r.train.terminal == first + k
    if k:
        c["bodies"] += 1
        c["train"] += r.train.width >= k
        c["train_end"] += r.train.terminal >= k
        c["earlier"] += r.earlier.width >= k
        c["earlier_end"] += r.earlier.terminal >= k
        c["either_end"] += max(r.earlier.terminal, r.train.terminal) >= k


def sixes(prompt: Words, t: Trace) -> Iterator[tuple[int, int, int, bool]]:
    """Check each six against external evidence, then strictly earlier draft text."""
    prior: set[Words] = set()
    left = prompt[1 - SHORT :]
    body = t.answer.words
    text = left + body
    for k in range(SHORT, len(body) + 1):
        end = k - SHORT + len(left)
        if end >= SHORT:
            prior.add(text[end - SHORT : end])
        a, b, c = fixed_flags(t.rows[k], SHORT)
        yield a, b, c, body[k - SHORT : k] in prior


def periodic(prompt: Words, body: Words) -> bool:
    """Test whether a six-visible article witness could reach beyond the cut."""
    return any(
        prompt[-d:] == body[:d] and body[d:] == body[:-d]
        for d in range(SHORT, min(len(prompt) + 1, len(body)))
    )


def windows(prompt: Words, t: Trace) -> Counter[str]:
    """Describe sliding runs and count each covered position once."""
    c: Counter[str] = Counter()
    c["n"] = 1
    c["words"] = len(t.answer.words)
    c.update(
        dict.fromkeys(
            [
                "windows",
                "train",
                "earlier",
                "prefix",
                "article",
                "seen",
                "covered",
                "echo_only",
                "fresh",
            ],
            0,
        )
    )
    stop = 0
    for j, (a, b, d, echo) in enumerate(sixes(prompt, t)):
        c["windows"] += 1
        c["train"] += a
        c["earlier"] += b
        c["prefix"] += d
        c["article"] += b or d
        if a or b or d:
            c["seen"] += 1
            c["covered"] += j + SHORT - max(j, stop)
            stop = j + SHORT
        elif echo:
            c["echo_only"] += 1
        else:
            c["fresh"] += 1
    c["all_seen"] = int(c["seen"] == c["windows"])
    c["any_echo_only"] = int(c["echo_only"] > 0)
    c["any_fresh"] = int(c["fresh"] > 0)
    c["periodic"] = int(periodic(prompt, t.answer.words))
    if c["periodic"] and c["fresh"]:
        raise ValueError("A periodic six must have a disjoint earlier occurrence")
    return c


def continuations(
    tables: tuple[Table, Table, Table],
    group: str,
    prompt: Words,
    drafts: dict[str, Trace],
) -> None:
    """Retain each stop separately, then fix the number of actual written positions."""
    table, stops, runs = tables
    for method, t in drafts.items():
        k = len(t.answer.words)
        stop = t.answer.stop
        bodies(table.at(group, method, "all"), t, k)
        bodies(table.at(group, method, stop), t, k)
        if stop == "End":
            boundaries(stops.at(group, method), t)
        for h in WINDOWS[:-1]:
            if k >= h:
                bodies(table.at(group, method, f"first{h}"), t, h)
        if k >= SHORT:
            c = windows(prompt, t)
            runs.at(group, method, "all").update(c)
            runs.at(group, method, stop).update(c)
            if t.rows[-1].greatest() < k:
                if method in {"history1", "history6"} and (
                    not c["periodic"] or stop != "limit"
                ):
                    raise ValueError(("Unexplained direct article draft", method, t))
                runs.at(group, method, "outside").update(c)


def contrast(c: Counter[str], key: str, *, a: bool, b: bool) -> None:
    """Keep the intersection and both directions. Neither follows by subtraction."""
    c[key + "_both"] += a and b
    c[key + "_left"] += a and not b
    c[key + "_right"] += b and not a


def compare(c: Counter[str], a: Trace, b: Trace, k: int, at: int = 0) -> None:
    """Use exactly the same opportunities on both sides of a comparison."""
    c["n"] += 1
    end = at + k
    left = len(a.answer.words) >= end
    right = len(b.answer.words) >= end
    c["left_reached"] += left
    c["right_reached"] += right
    if not (left and right):
        return
    c["paired"] += 1
    c["same"] += a.answer.words[at:end] == b.answer.words[at:end]
    x, y = a.rows[end], b.rows[end]
    contrast(c, "train", a=x.train.width >= k, b=y.train.width >= k)
    contrast(
        c,
        "article",
        a=max(x.earlier.width, x.prefix.width) >= k,
        b=max(y.earlier.width, y.prefix.width) >= k,
    )
    contrast(c, "outside", a=x.greatest() < k, b=y.greatest() < k)
    if not at and (initial := a.rows[0].train.width):
        c["supported"] += 1
        contrast(
            c,
            "retained",
            a=x.train.width == k + initial,
            b=y.train.width == k + initial,
        )


def unequal(a: Words, b: Words) -> int | None:
    """Return the count of positions up to and including the first unequal Mass."""
    for k, (x, y) in enumerate(zip(a, b, strict=False), start=1):
        if x != y:
            return k
    return None


def paired(
    table: Table, after: Table, group: str, drafts: dict[str, Trace], *, clear: bool
) -> None:
    """Hold the exact length fixed, then follow the first error in each writer."""
    for left, right in PAIRS:
        a, b = drafts[left], drafts[right]
        for k in WINDOWS:
            compare(table.at(group, left, right, str(k)), a, b, k)
        if clear and (left, right) == PAIRS[0]:
            compare(table.at(group, left, right, "12_clear"), a, b, 12)
    author = drafts["author"]
    for method, t in drafts.items():
        if not t.steps:
            continue
        first = unequal(t.answer.words, author.answer.words)
        if first is not None:
            for k in WINDOWS[:2]:
                compare(after.at(group, method, str(k)), t, author, k, first)
