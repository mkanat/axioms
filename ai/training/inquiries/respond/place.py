"""Find missing intervals between Collections in the arrangements used for writing."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import fold
from ai.training.inquiries.respond.forms import HEAD, positions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.respond.forms import Form, Record, Support


class Plan(NamedTuple):
    """Visible answer-free arrangement, including a chosen cut in the question."""

    form: Form
    support: Support
    parts: tuple[Words, ...]
    left: Words
    right: Words

    def reused(self, form: Form) -> Plan:
        """Change the order or gaps but keep the question intervals."""
        return Plan(form, self.support, self.parts, *form.render(self.parts))

    @property
    def intact(self) -> bool:
        """Indicate whether the question moved as a single Collection."""
        return len(self.parts) == 1

    def write(self, a: Words, end: str) -> Words:
        """Place A, use the observed initial-case preference, then finish the row."""
        if not a:
            return ()
        words = (*self.left, *a, *self.right)
        if 2 * self.support.title > self.support.count:
            first = words[0]
            return (first[0].upper() + first[1:], *words[1:], end)
        return (*words, end)

    def order(self) -> tuple[int, ...]:
        """Give priority to more required literal positions and complete witnesses."""
        s = self.support
        return (
            len(self.form.head) + sum(map(len, self.form.gaps)),
            int(bool(s.complete)),
            s.count,
            s.complete,
        )

    def reversed(self) -> Plan:
        """Reverse the blocks while preserving the intervening words in their slots."""
        return self.reused(self.form._replace(order=self.form.order[::-1]))


class Inventory:
    """Keep all observed arrangements sharing an opening in a reproducible order."""

    def __init__(self, record: Record) -> None:
        """Index the observed arrangements by the question opening alone."""
        self.record = record
        self.beginnings: dict[Words, list[Form]] = defaultdict(list)
        for f in sorted(record.rules):
            self.beginnings[f.head].append(f)

    def plans(self, q: Words) -> Iterator[Plan]:
        """Move all remaining words as one block or cut the body into two."""
        if not q or q[-1].casefold() != self.record.q_end:
            return
        prefix = fold(q)
        for width in range(1, min(HEAD + 1, len(q) - 1)):
            body = q[width:-1]
            for f in self.beginnings.get(prefix[:width], ()):
                support = self.record.rules[f]
                for j in (len(body),) if len(f.order) == 2 else range(1, len(body)):
                    parts = (body,) if j == len(body) else (body[:j], body[j:])
                    yield Plan(f, support, parts, *f.render(parts))


class Slot(NamedTuple):
    """An interval licensed by matching all the other positions."""

    plan: Plan
    lo: int
    hi: int

    def boundary(self, row: Words, record: Record) -> int:
        """Compare the Mass immediately outside the unanchored end of A."""
        if not self.plan.left:
            return record.left[row[self.lo - 1] if self.lo else ""]
        if not self.plan.right:
            return record.right[row[self.hi] if self.hi < len(row) else ""]
        return record.lengths[self.hi - self.lo]

    def rank(self, row: Words, record: Record, how: str) -> tuple[int, ...]:
        """Resolve alternatives by evidence, then the earlier location and shorter A."""
        length = self.hi - self.lo
        common = record.lengths[length]
        count = {"short": -length, "usual": common}.get(how, self.boundary(row, record))
        return (*self.plan.order(), count, common, -self.lo, -length)

    def carry(self, row: Words, end: str) -> Words:
        """Extend the unanchored end to the boundary, holding both anchors fixed."""
        i, j = self.lo, self.hi
        if not self.plan.left:
            while i and row[i - 1].casefold() != end:
                i -= 1
        if not self.plan.right:
            while j < len(row) and row[j].casefold() != end:
                j += 1
        return row[i:j]


def slots(plan: Plan, row: Words, record: Record) -> Iterator[Slot]:
    """Look for the body plus intervening positions with A still unspecified."""
    left, right = fold(plan.left), fold(plan.right)
    if left:
        for a in positions(row, left):
            i = a + len(left)
            for length in record.lengths:
                j = i + length
                if (
                    j + len(right) <= len(row)
                    and row[j : j + len(right)] == right
                    and record.p_end not in row[a : j + len(right)]
                ):
                    yield Slot(plan, i, j)
    elif right:
        for j in positions(row, right):
            for length in record.lengths:
                i = j - length
                if i >= 0 and record.p_end not in row[i : j + len(right)]:
                    yield Slot(plan, i, j)
    else:
        raise ValueError("An active plan needs a visible anchor")


WAYS = ("place", "short", "usual", "single", "side", "reversed", "complete")


def options(inventory: Inventory, q: Prompt) -> dict[str, Slot]:
    """Compare ordinary and reversed placements and two restrictions on the body."""
    row = fold(q.passage)
    record = inventory.record
    best: dict[str, tuple[int, ...]] = {}
    result: dict[str, Slot] = {}

    def consider(c: Slot, tag: str) -> None:
        value = c.rank(row, record, tag)
        if tag not in best or value > best[tag]:
            best[tag] = value
            result[tag] = c

    for plan in inventory.plans(q.question):
        for c in slots(plan, row, record):
            for tag in ("place", "short", "usual"):
                consider(c, tag)
            if plan.intact:
                consider(c, "single")
            if plan.support.complete:
                consider(c, "complete")
        for c in slots(plan.reversed(), row, record):
            consider(c, "reversed")
        if plan.intact:
            side = plan.reused(plan.form._replace(gaps=((),)))
            for c in slots(side, row, record):
                consider(c, "side")
    return result


def propose(inventory: Inventory, q: Prompt) -> dict[str, Words]:
    """Give short answers, or an empty tuple if no placement fits."""
    choices = options(inventory, q)
    out = {
        tag: () if tag not in choices else q.passage[choices[tag].lo : choices[tag].hi]
        for tag in WAYS
    }
    out["carry"] = (
        choices["place"].carry(q.passage, inventory.record.p_end)
        if "place" in choices
        else ()
    )
    return out
