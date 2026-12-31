"""Recount a sample from the training postings with an independent implementation."""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.tables import MISSING, Text, numbers, pad

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Receipt, Words

MARK = 1 << 31
MAXIMUM = 1024


def agree(x: object, y: object) -> None:
    """Keep checks active regardless of Python optimization settings."""
    if x != y:
        raise ValueError(f"{x!r} differs from {y!r}")


def ordered(old: Words, prompt: Words) -> tuple[int, int, int, int]:
    """Compare each possible agreeing pair with every earlier pair."""
    positions = [(0, 0, 0, 0)]
    for j, y in enumerate(prompt, 1):
        added = []
        for i, x in enumerate(old, 1):
            if x != y:
                continue
            score = max(
                (m + 1, adj + (i == a + 1 and j == b + 1))
                for a, b, m, adj in positions
                if i > a
            )
            added.append((i, j, *score))
        positions.extend(added)
    return max(positions, key=lambda z: (z[2], z[3], z[1], -abs(z[1] - z[0]), -z[0]))


def nearest(old: Words, visible: Words) -> tuple[int, int]:
    """Find every ending starting with the widest candidate."""
    for width in range(min(len(old), len(visible)), 0, -1):
        last = visible[-width:]
        found = [i for i in range(width, len(old) + 1) if old[i - width : i] == last]
        if found:
            return width, min(found, key=lambda i: abs(i - len(visible)))
    return 0, 0


def adapt(reply: Words, old: Words, g: int) -> Words:
    """Consider all feasible returns before choosing among them."""
    if not reply[0] and not old:
        return tuple(range(MARK, MARK + 6))
    candidates = [
        (j, abs(k - g - j), k)
        for k in range(min(13, len(old)))
        for j in range(5)
        if reply[j] and pad(old[k:])[: 6 - j] == reply[j:]
    ]
    if candidates:
        j, _, k = min(candidates)
        return (*reply[:j], *range(MARK + k, MARK + k + 6 - j))
    return reply


def restore(rule: Words, old: Words) -> Words:
    """Read old positions, retaining an earlier stop."""
    result: list[int] = []
    for word in rule:
        if not word or word >= MARK + len(old):
            break
        result.append(old[word - MARK] if word >= MARK else word)
    return pad(result)


def ballot(votes: dict[int, Words]) -> tuple[int, int, int]:
    """Keep positions in source order. Counter preserves first appearance."""
    ranked = sorted(votes)
    selected, count = Counter(votes[p] for p in ranked).most_common(1)[0]
    whole = next(p for p in ranked if votes[p] == selected)
    for k in range(6):
        first = Counter(votes[p][k] for p in ranked).most_common(1)[0][0]
        ranked = [p for p in ranked if votes[p][k] == first]
    return whole, ranked[0], count


class Sample(NamedTuple):
    """Only the two supplied inputs and already written outputs."""

    old: Words
    prefix: Words
    ticket: Receipt


class Source:
    """Use the independently stored postings and raw training texts."""

    def __init__(self, path: Path) -> None:
        """Map training evidence without compiled routines."""
        self.old = Text(path / "old")
        self.current = Text(path / "current")
        self.next = numbers(path / "next")
        self.states = mapped(path / "states")
        self.literal = numbers(path / "current.positions")
        self.joint = numbers(path / "pair.positions")
        self.bounds = numbers(path / "pair.counts")
        self.totals: Counter[str] = Counter()

    def group(self, index: memoryview[int], last: int) -> memoryview[int]:
        """Find all occurrences of the final visible word."""
        if last + 1 >= len(self.bounds):
            return index[:0]
        return index[self.bounds[last] : self.bounds[last + 1]]

    def before(self, pos: int, width: int) -> Words:
        """Read backwards, including the first occurrence of Start."""
        words = tuple(self.current.text[max(0, pos + 1 - width) : pos + 1])[::-1]
        return words[: words.index(0) + 1] if 0 in words else words

    def after(self, pos: int) -> Words:
        """Read a single six-position answer."""
        words = tuple(self.current.text[pos + 1 : pos + 7])
        return pad(words[: words.index(0)] if 0 in words else words)

    def tail(self, pos: int, width: int) -> Words:
        """Use at most the first paragraph boundary."""
        p = self.next[pos]
        words = tuple(self.old.text[p : p + width])
        return words[: words.index(0)] if 0 in words else words

    def literal_vote(self, sample: Sample) -> None:
        """Compare complete left contexts in reverse order."""
        visible = sample.prefix
        data, responses = sample.ticket
        index = self.group(self.literal, visible[-1])
        target = visible[::-1]
        if not index:
            agree((data.n, data.w), (0, 0))
            self.totals["no_literal"] += 1
            return

        def key(p: int) -> Words:
            return self.before(p, len(target))

        i = bisect_left(index, target, key=key)
        possible = index[max(0, i - 1) : i + 1]
        width = max(
            n
            for p in possible
            for n in range(1, len(target) + 1)
            if self.before(p, n) == target[:n]
        )
        agree(data.w, width)
        a = bisect_left(index, target[:width], key=key)
        b = bisect_left(index, (*target[:width], MISSING), key=key)
        agree(data.n, b - a)
        self.totals["literal_ranges"] += 1
        if b - a <= MAXIMUM:
            votes = {p: self.after(p) for p in index[a:b]}
            whole, column, _ = ballot(votes)
            agree((whole, column), (data.current, data.current_col))
            agree(responses["literal"], votes[whole])
            agree(responses["columns"], votes[column])
            self.totals["literal_recounts"] += 1

    def both(self, sample: Sample) -> memoryview[int]:
        """Search a tuple of alternating signed positions in one comparison."""
        data = sample.ticket.data
        index = self.group(self.joint, sample.prefix[-1])
        before = sample.prefix[::-1]
        after = sample.old[data.anchor :]

        def key(p: int) -> Words:
            a = pad(self.before(p, 6))
            b = pad(self.tail(p, 6))
            pairs = zip(a, b, strict=True)
            return (self.states[p], *(w for xy in pairs for w in xy))

        target = (
            data.state,
            *(w for xy in zip(pad(before), pad(after), strict=True) for w in xy),
        )
        i = bisect_left(index, target, key=key)
        possible = [key(pos) for pos in index[max(0, i - 1) : i + 1]]
        width = max(
            (n for n in range(3, 14) if any(p[:n] == target[:n] for p in possible)),
            default=0,
        )
        if not width:
            agree((data.l1, data.r1, data.n1), (0, 0, 0))
            self.totals["no_joint"] += 1
            return index[:0]
        a = bisect_left(index, target[:width], key=key)
        b = bisect_left(index, (*target[:width], MISSING), key=key)
        left = min(width // 2, len(before) + 1)
        right = min((width - 1) // 2, len(after) + 1)
        agree((data.l1, data.r1, data.n1), (left, right, b - a))
        self.totals["joint_ranges"] += 1
        return index[a:b]

    def placements(self, sample: Sample, voters: Sequence[int]) -> None:
        """Recount whole, column, rotated, literal and late votes."""
        data, issued = sample.ticket
        tail = sample.old[data.anchor :]
        words = {p: self.after(p) for p in voters}
        past = {p: self.tail(p, 18) for p in voters}
        moves = {p: adapt(words[p], past[p], data.gap) for p in voters}
        raw, _, _ = ballot(words)
        whole, column, count = ballot(moves)
        agree(
            (whole, column, count, raw),
            (data.site, data.column, data.support, data.raw_site),
        )
        agree(issued["marked"], restore(moves[whole], tail))
        agree(issued["marked_col"], restore(moves[column], tail))
        agree(issued["raw"], words[raw])
        agree(issued["donor"], words[whole])
        agree(issued["late"], restore(moves[raw], tail))
        order = sorted(voters)
        rotated = {
            p: adapt(words[p], past[q], data.gap)
            for p, q in zip(order, order[1:] + order[:1], strict=True)
        }
        agree(issued["rotated"], restore(rotated[ballot(rotated)[0]], tail))
        self.totals["placement_recounts"] += 1
        self.totals["placement_voters"] += len(voters)
        self.totals["placement_multiple"] += len(voters) > 1

    def audit(self, sample: Sample) -> None:
        """Check a real example independently of writing and scoring."""
        data = sample.ticket.data
        before, after, mass, pairs = ordered(sample.old, sample.prefix)
        agree(
            (before, len(sample.prefix) - after, mass, pairs),
            (data.anchor, data.gap, data.matched, data.neighbors),
        )
        agree(nearest(sample.old, sample.prefix), (data.old_width, data.nearest))
        self.totals["alignments"] += 1
        self.literal_vote(sample)
        voters = self.both(sample)
        if data.flags & 1 and len(voters) <= MAXIMUM:
            self.placements(sample, voters)
