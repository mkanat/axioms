"""Identify first departures and check later commitments at the original training site."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.reading.material import LIMIT, SHORT
from ai.training.prose.free.sources.passages import contrast, unequal

if TYPE_CHECKING:
    from collections import Counter
    from collections.abc import Iterator

    from ai.training.prose.free.reading.material import Words
    from ai.training.prose.free.sample import Opening
    from ai.training.prose.free.sources.passages import Table
    from ai.training.prose.free.sources.records import Book, Trace


def events(t: Trace) -> Iterator[tuple[str, int]]:
    """Attribute only the first loss of each kind, indexing real emissions from one."""
    initial = t.rows[0].train.width
    attached = initial > 0
    train = external = True
    for k, r in enumerate(t.rows[1:], start=1):
        if attached and r.train.width < initial + k:
            yield "lost_width", k
            attached = False
        if train and r.train.width < k:
            yield "left_train", k
            train = False
        if external and r.greatest() < k:
            yield "left_all", k
            external = False
    if (
        attached
        and t.answer.stop == "End"
        and t.rows[-1].train.terminal < initial + len(t.answer.words)
    ):
        yield "lost_at_end", len(t.answer.words) + 1


def departures(table: Table, group: str, drafts: dict[str, Trace]) -> None:
    """Use the actual committed position and separate resumed writing from the start."""
    author = drafts["author"].answer.words
    for method, t in drafts.items():
        if not t.steps:
            continue
        first = unequal(t.answer.words, author)
        for event, k in events(t):
            d = next(d for d in t.steps if d.offset < k <= d.offset + d.taken)
            c = table.at(group, method, event, d.via)
            c["n"] += 1
            c["first_decision"] += not d.offset
            c["first_six"] += k <= SHORT
            for slot in range(1, SHORT + 1):
                c[f"slot{slot}"] += slot == k - d.offset
            c["after_error"] += first is not None and k > first
            c["at_error"] += k == first
            if k + SHORT < len(t.rows):
                r = t.rows[k + SHORT]
                c["next_six"] += 1
                c["next_train"] += r.train.width >= SHORT
                c["next_article"] += max(r.earlier.width, r.prefix.width) >= SHORT
                c["next_outside"] += r.greatest() < SHORT


def following(words: memoryview[int], p: int, limit: int = LIMIT) -> Words:
    """Read words after a training origin within its own paragraph only."""
    if not 2 <= p < len(words) or not words[p]:
        raise ValueError(("Invalid training origin", p))
    text = tuple(words[p + 1 : p + limit + 1])
    return text[: text.index(0)] if 0 in text else text


def origins(c: Counter[str], train: memoryview[int], t: Trace) -> None:
    """Check physical continuity, which can differ from having a matching witness."""
    c["n"] += 1
    words = t.answer.words
    p = t.steps[0].origin
    if not words or not p:
        return
    donor = following(train, p)
    copied = words == donor[: len(words)]
    c["with_site"] += 1
    c["first_exact"] += copied
    c["ended"] += t.answer.stop == "End"
    c["exact_end"] += t.answer.stop == "End" and words == donor
    if len(t.steps) < 2:
        return
    c["reopened"] += 1
    c["reopened_exact"] += copied
    left = back = changed = unrecorded = False
    for d in t.steps[1:]:
        if d.offset <= len(donor) and d.origin == p + d.offset:
            back |= left
            c["at_first_site"] += 1
        else:
            left = True
            changed |= bool(d.origin)
            unrecorded |= not d.origin
        c["later_steps"] += 1
    c["left"] += left
    c["changed_site"] += changed
    c["unrecorded"] += unrecorded
    c["back"] += back
    c["left_exact"] += left and copied
    initial = t.rows[0].train.width
    retained = bool(initial) and t.rows[-1].train.width == initial + len(words)
    c["left_retained"] += left and retained


class Move(NamedTuple):
    """A verified exchange and the donor tail in the new coordinates."""

    origin: int
    offset: int
    x: Words
    y: Words
    donor: Words
    start: int
    complete: bool
    source: Words

    def has_x(self, text: Words) -> bool:
        """Check the whole new occupant, including any part beyond six."""
        return text[self.offset : self.offset + len(self.x)] == self.x

    def site(self, at: int) -> int:
        """Shift later commitments by the difference in occupant widths."""
        if at < self.offset + len(self.x):
            raise ValueError("Still inside the exchanged interval")
        return self.origin + at + len(self.y) - len(self.x)


def move(b: Book, q: Opening, t: Trace) -> Move:
    """Check both placements and replay the first commitment with the prescribed X."""
    _, p, x, y, _, _, w, v, h, *_ = b.ballot(q.n, t.answer)
    first = t.steps[0]
    if first.via != "confirmed" or first.origin != p or x + w > q.cut:
        raise ValueError(("Unconfirmed or inconsistent initial exchange", q, first))
    a = b.starts[q.row] + x
    local = tuple(b.words[a : a + w])
    other = tuple(b.training[y : y + v])
    source = following(b.training, p, LIMIT + v)
    if local == other or not w or not v or other != source[h : h + v]:
        raise ValueError(("Donor exchange mismatch", q, p, x, y))
    shifted = source[:h] + local + source[h + v :]
    actual = t.answer.words + ((0,) if t.answer.stop == "End" else ())
    if (*shifted, 0)[:SHORT] != actual[:SHORT]:
        raise ValueError(("Initial transfer mismatch", q, first, shifted[:SHORT]))
    start = max(h + w, SHORT)
    return Move(
        p,
        h,
        local,
        other,
        shifted[start:],
        start,
        t.answer.words[h : h + w] == local,
        source,
    )


def return_six(a: Words, b: Words) -> tuple[int, int]:
    """Count opportunity and occurrence of an aligned six after a real mismatch."""
    length = min(len(a), len(b))
    first = unequal(a, b)
    if first is None or first + SHORT > length:
        return 0, 0
    back = any(
        a[j : j + SHORT] == b[j : j + SHORT] for j in range(first, length - SHORT + 1)
    )
    return 1, int(back)


def tail(c: Counter[str], m: Move, k: int, t: Trace, author: Words) -> None:
    """Check each tail against both donor and original at the corresponding offsets."""
    c["n"] += 1
    c["clipped"] += m.start > SHORT
    if not m.complete:
        return
    c["complete_x"] += 1
    written = t.answer.words[m.start :]
    c["writer"] += len(written) >= k
    c["donor"] += len(m.donor) >= k
    if len(written) < k or len(m.donor) < k:
        return
    c["paired"] += 1
    identical = written[:k] == m.donor[:k]
    c["donor_hit"] += identical
    outside = t.rows[m.start + k].greatest() < m.start + k
    c["outside"] += outside
    c["outside_donor"] += outside and identical
    named = any(
        d.origin == m.site(d.offset)
        for d in t.steps
        if m.start <= d.offset < m.start + k
    )
    c["named"] += named
    c["named_hit"] += named and identical
    eligible, back = return_six(written, m.donor)
    c["miss_then_six"] += eligible
    c["back_six"] += back
    if len(author) >= m.start + k:
        original = author[m.start : m.start + k]
        c["all_three"] += 1
        c["writer_donor"] += identical
        c["writer_author"] += written[:k] == original
        c["donor_author"] += m.donor[:k] == original
        c["all_same"] += identical and written[:k] == original


def shift(c: Counter[str], m: Move, k: int, text: Words) -> None:
    """Compare two prespecified displacements after both occupant intervals."""
    c["n"] += 1
    if not m.has_x(text):
        return
    c["complete_x"] += 1
    j = max(m.start, m.offset + len(m.y))
    d = j + len(m.y) - len(m.x)
    c["reached"] += len(text) >= j + k
    c["available"] += len(m.source) >= max(j, d) + k
    if len(text) < j + k or len(m.source) < max(j, d) + k:
        return
    c["paired"] += 1
    observed = text[j : j + k]
    contrast(
        c, "match", a=m.source[d : d + k] == observed, b=m.source[j : j + k] == observed
    )


def moves(
    tables: tuple[Table, Table],
    book: Book,
    group: str,
    q: Opening,
    drafts: dict[str, Trace],
) -> None:
    """Inspect the six-at-a-time confirmed writer on each panel separately."""
    t = drafts["combined6"]
    if t.steps[0].via != "confirmed":
        if group == "move":
            raise ValueError(("Move without confirmation", q))
        return
    table, shifts = tables
    author = drafts["author"].answer.words
    m = move(book, q, t)
    width = "equal" if len(m.x) == len(m.y) else "unequal"
    matches = len(author) >= SHORT and t.answer.words[:SHORT] == author[:SHORT]
    for key in ("all", width, "exact_six" if matches else "other"):
        for k in (SHORT, 2 * SHORT):
            tail(table.at(group, key, str(k)), m, k, t, author)
    if width == "unequal":
        scopes = ["all"]
        if matches:
            scopes.append("exact_six")
        if m.start == SHORT:
            scopes.append("unclipped")
        for measured, text in (("combined6", t.answer.words), ("author", author)):
            for scope in scopes:
                for k in (SHORT, 2 * SHORT):
                    shift(shifts.at(group, measured, scope, str(k)), m, k, text)
