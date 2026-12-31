"""Reconstruct the broader votes on independently derived supporters."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.write.verify.positions import (
    Boundaries,
    Move,
    choose,
    contained,
    transplant,
)
from ai.training.descriptions.write.verify.votes import Answer, nearest, winner

if TYPE_CHECKING:
    from ai.training.descriptions.write.verify.load import Pairs
    from ai.training.descriptions.write.verify.positions import Proposal, Words
    from ai.training.descriptions.write.verify.votes import Decisions

EMPTY = Answer("end", ())


class Entry(NamedTuple):
    """One full candidate with its original observations and their direct counts."""

    words: Words
    old: Words
    original: Words
    positions: int
    origins: int
    linked: int
    common: int


def entry(
    words: Words,
    page: Proposal,
    old: Words,
    visible: set[int],
    counts: memoryview[int],
) -> Entry:
    """Count missing positions, including separate occurrences of one Mass."""
    absent = [w for w in words if w not in visible]
    linked = sum(w in old for w in absent)
    common = sum(2 * counts[3 * w + 2] > counts[3 * w + 1] for w in absent)
    return Entry(
        words,
        old,
        page.raw,
        page.source.width + page.source.extra,
        len(words) - len(absent) + 1,
        linked,
        common,
    )


def tail(rows: list[Entry], prefix: Words) -> list[Words]:
    """Try each length, then the same column, then earliest ending per page."""
    for length in range(len(prefix), 0, -1):
        last = prefix[-length:]
        hits = []
        same = []
        for row in rows:
            text = row.words
            if text[len(prefix) - length : len(prefix)] == last:
                same.append(text[len(prefix) :])
                continue
            for j in range(length, len(text) + 1):
                if text[j - length : j] == last:
                    hits.append(text[j:])
                    break
        if same or hits:
            return same or hits
    return []


def edge(rows: list[Entry], visible: Words, prefix: Words) -> list[Words]:
    """Try a short ending of the prefix against all allowed replacement widths."""
    for size in range(1, min(5, len(prefix)) + 1):
        pos = len(prefix) - size
        new = prefix[pos:]
        if not contained(visible, new):
            continue
        for n in range(1, 6):
            hits = []
            for row in rows:
                y = row.words[pos : pos + n]
                if len(y) != n or row.words[:pos] != prefix[:pos]:
                    continue
                if (
                    y[0] != new[0]
                    and y[-1] != new[-1]
                    and contained(row.old, y)
                    and not contained(visible, y)
                    and not contained(row.old, new)
                ):
                    hits.append(row.words[pos + n :])
            if hits:
                return hits
    return []


def elected(
    rows: list[Entry], cut: int, fallback: Answer, mode: str = "pages"
) -> Answer:
    """Vote after applying any required restriction to the list of supporters."""
    if not rows:
        return fallback
    counts: Counter[Words] = Counter()
    for row in rows:
        ballots = 1
        if mode == "positions":
            ballots = row.positions
        elif mode == "origins":
            ballots = row.origins
        counts[row.words[cut:]] += ballots
    return Answer("end", counts.most_common(1)[0][0])


def columns(rows: list[Entry], cut: int, fallback: Answer) -> Answer:
    """Choose a length and vote independently at each remaining position."""
    if not rows:
        return fallback
    length = Counter(len(row.words) for row in rows).most_common(1)[0][0]
    chosen = [row.words for row in rows if len(row.words) == length]
    words = tuple(
        Counter(v[i] for v in chosen).most_common(1)[0][0] for i in range(cut, length)
    )
    return Answer("end", words)


def groups(rows: list[Entry], cut: int, fallback: Answer) -> dict[str, Answer]:
    """Keep the smallest number of broken implications separately in each direction."""
    out = {
        "positions": elected(rows, cut, fallback, "positions"),
        "origins": elected(rows, cut, fallback, "origins"),
        "parallel": columns(rows, cut, fallback),
    }
    for key in ("linked", "common"):
        minimum = min((getattr(r, key) for r in rows), default=0)
        subset = [r for r in rows if getattr(r, key) == minimum]
        out[key] = elected(subset, cut, fallback)
        out[key + "_positions"] = elected(subset, cut, fallback, "positions")
    return out


class Study:
    """Retain the full rank order for all ties, including the first matching page."""

    def __init__(self, observed: Decisions, pairs: Pairs, visible: Words) -> None:
        """Reconstruct all placements independently using the original visible spans."""
        self.primary = observed
        self.visible = visible
        self.plain: list[Entry] = []
        self.moved: list[Entry] = []
        self.three: list[Words] = []
        frame = Boundaries(visible)
        present = set(visible)
        for page in observed.any:
            old = pairs.prose.row(page.source.page)
            self.plain.append(entry(page.raw, page, old, present, pairs.observed))
            self.moved.append(
                entry(page.answers["less"], page, old, present, pairs.observed)
            )
            offers = sorted(
                [m for m in frame.intervals(old, page.raw) if m.left + m.right >= 3],
                key=Move.rank,
            )
            self.three.append(transplant(visible, page.raw, choose(offers, "less")))

    def paired(
        self, rows: list[Entry], prefix: Words, fallback: Answer, *, raw: bool
    ) -> tuple[dict[str, Answer], list[int]]:
        """Count the exact, tail and open-edge supporters of one set of descriptions."""
        cut = len(prefix)
        exact = [row for row in rows if row.words[:cut] == prefix]
        fallback_rows: list[Words] = []
        changed: list[Words] = []
        ordinary = elected(exact, cut, fallback)
        outcomes = groups(exact, cut, fallback)
        outcomes["serial"] = nearest([r.words for r in exact], prefix, fallback)
        outcomes["reopen"] = nearest(
            [r.words for r in rows], prefix, fallback, reopen=True
        )
        events = [len(exact)]
        if prefix:
            if not exact:
                fallback_rows = tail(rows, prefix)
                changed = edge(rows, self.visible, prefix)
            events.extend((len(fallback_rows), len(changed)))
            outcomes["tail"] = (
                Answer("end", winner(fallback_rows)) if fallback_rows else ordinary
            )
            outcomes["edge"] = Answer("end", winner(changed)) if changed else ordinary
            outcomes["both"] = outcomes["edge"] if changed else outcomes["tail"]
            outcomes["close"] = outcomes["both"] if any(events) else EMPTY
        if raw:
            outcomes = {key + "_raw": value for key, value in outcomes.items()}
        elif not prefix:
            outcomes["original"] = (
                Answer(
                    "end",
                    next(row.original for row in rows if row.words == ordinary.words),
                )
                if rows
                else fallback
            )
        outcomes["unaltered" if raw else "broad"] = ordinary
        return outcomes, events

    def answer(
        self, prefix: Words, direct: tuple[Answer, Answer]
    ) -> tuple[dict[str, Answer], Words]:
        """Check every rule and supporter count for one opening."""
        primary = self.primary.answer(prefix, *direct)
        out = {key: primary[key] for key in ("shared", "repeated", "wider")}
        events = [len(self.plain)]
        for key, texts in (
            ("three", self.three),
            ("displaced", [p.answers["shift"] for p in self.primary.any]),
        ):
            exact = [
                text[len(prefix) :] for text in texts if text[: len(prefix)] == prefix
            ]
            out[key] = Answer("end", winner(exact)) if exact else direct[0]
        for rows in (self.plain, self.moved):
            more, n = self.paired(rows, prefix, direct[0], raw=rows is self.plain)
            events.extend(n)
            out.update(more)
        if prefix:
            out["stop"] = EMPTY
        return out, tuple(events)
