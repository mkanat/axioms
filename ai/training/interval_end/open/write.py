"""Complete an arbitrary opening by comparing unfinished and completed intervals."""

from __future__ import annotations

import argparse
import re
from array import array
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.pg19 import TOKEN
from ai.training.interval_end.after.evidence import Memory
from ai.training.interval_end.after.write import possible, visible
from ai.training.interval_end.observations import NONE, Columns, Direct
from ai.training.interval_end.write import decide, stronger

if TYPE_CHECKING:
    from ai.training.interval_end.after.evidence import Part
    from ai.training.interval_end.after.write import Prompt
    from ai.training.interval_end.write import Winner

RULES = (
    "local",
    "firm",
    "pending",
    "frequency",
    "now",
    "older",
    "closed",
    "join_now",
    "joint",
    "guard",
    "combined",
    "exposure",
)
RUNS = RULES
LIMIT = 15
type Option = Offer | None


class Offer(NamedTuple):
    """A fraction, exact context, relationship to z and support for the whole proposal."""

    cell: Direct
    span: Part
    z: int
    age: int
    width: int
    d: int
    exact: int

    def beats(self, other: Offer) -> bool:
        """Prefer more hits, then the most recent relation, wider opening and nearer position."""
        a, b = self.cell, other.cell
        diff = a.hits * b.size - b.hits * a.size
        if diff:
            return diff > 0
        return (a.hits, -self.age, self.width, -self.d, -a.word) > (
            b.hits,
            -other.age,
            other.width,
            -other.d,
            -b.word,
        )

    def checked(self) -> Option:
        """Suppress contrary direct witnesses. Allow an entirely new context."""
        return self if self.exact else None


def best(*offers: Option) -> Option:
    """Compare proposals which have already beaten the strongest local fraction."""
    choice = None
    for offer in offers:
        if offer and (not choice or offer.beats(choice)):
            choice = offer
    return choice


class Decision(NamedTuple):
    """Complete control panel, reusing the very same local rival throughout."""

    width: int
    direct: Direct
    raw: Option = None
    common: Option = None
    current: Option = None
    past: tuple[Offer, ...] = ()

    def choices(self) -> dict[str, Option]:
        """Change admissible alignments or one veto at a time."""
        pending = self.raw.checked() if self.raw else None
        common = self.common.checked() if self.common else None
        older = best(*self.past)
        current = self.current
        completed = best(current, older)
        checked = best(
            current.checked() if current else None, *(r.checked() for r in self.past)
        )
        return {
            "local": None,
            "firm": self.raw,
            "pending": pending,
            "frequency": common,
            "now": current,
            "older": older,
            "closed": completed,
            "join_now": best(pending, current),
            "joint": best(pending, completed),
            "guard": best(pending, checked),
            "combined": best(common, completed),
            "exposure": best(common, checked),
        }

    def active(self) -> bool:
        """Check for any earlier proposal before computing the individual comparisons."""
        return bool(self.raw or self.common or self.current or self.past)


def word(d: Decision, offer: Option) -> int:
    """Keep the local answer if no earlier proposal was selected."""
    return offer.cell.word if offer else d.direct.word


class Writer:
    """Choose every token from fixed observations in B and the visible prompt."""

    def __init__(self, memory: Memory) -> None:
        """Cache only fully visible inputs to the same alignment."""
        self.mem = memory
        self.c = memory.c
        self.known: dict[Part, Prompt | None] = {}

    def exact(self, context: Part, t: int) -> int:
        """Return -1 for absent context, 0 for contrary witnesses and 1 for support."""
        tab = self.c.table
        if not tab.contains(context):
            return -1
        if t:
            return int(tab.contains((*context, t)))
        query = array("I", context)
        n = len(query)
        for p in tab.witnesses(context, min(3, n)):
            if (
                tab.text[p + 1] == 0
                and p + 1 >= n
                and tab.text[p + 1 - n : p + 1] == query
            ):
                return 1
        return 0

    def pending(self, given: list[int], trial: Winner | None) -> Option:
        """Reconstruct U G and check for evidence against the stronger proposal."""
        if not trial:
            return None
        z, d = -trial.minus_z, -trial.minus_d
        active = tuple(given[1 - d - trial.width :])
        cell = Direct(z, trial.hits, trial.size)
        return Offer(cell, active, z, -1, trial.width, d, self.exact(active, z))

    def previous(self, given: list[int], age: int) -> Prompt | None:
        """Find the wider, then nearer U responsible for a visible closing."""
        stop = len(given) - age
        if stop < 5 or given[stop - 1] not in self.mem.ends:
            return None
        recent = given[max(0, stop - 11) : stop]
        key = tuple(recent)
        if key not in self.known:
            if len(self.known) >= 65536:
                self.known.clear()
            self.known[key] = visible(self.mem, recent)
        return self.known[key]

    def completed(self, given: list[int], age: int, local: Direct) -> Option:
        """Use U…z with all emitted or supplied T, preferring the same first interior Mass."""
        query = self.previous(given, age)
        if not query:
            return None
        tail = tuple(given[-age:]) if age else ()
        facts = self.mem.pattern(query.key, tail)
        cell = facts.start.get(query.gap[0], facts.pooled)
        if not stronger(cell.hits, cell.size, local):
            return None
        a, _, z = query.key
        span = (*query.original(), z, *tail)
        return Offer(
            cell,
            span,
            z,
            age,
            2 if a else 1,
            len(query.gap) + 1,
            self.exact(span, cell.word),
        )

    def step(self, given: list[int]) -> Decision:
        """Supply only the prefix. Older closings remain visible through four later Masses."""
        last = given[-1]
        if last < 1:
            return Decision(
                0, self.c.second.get(given[-2], NONE) if len(given) > 1 else NONE
            )
        width, local = self.c.nearest(given)
        raw = common = None
        if self.mem.letters[last] and len(given) > 1 and possible(self.mem, given):
            prior = decide(self.c, given[-10:])
            raw = self.pending(given, prior.changes.get("firm"))
            common = self.pending(given, prior.changes.get("firm_exposure"))
        now = self.completed(given, 0, local)
        past = tuple(a for i in range(1, 5) if (a := self.completed(given, i, local)))
        return Decision(width, local, raw, common, now, past)

    def longer(self, given: list[int], d: Decision) -> tuple[int, int]:
        """Let the exact suffix control use the same fifteen visible tokens."""
        if len(given) < 4 or d.width == 0:
            return d.width, d.direct.word
        tab = self.c.table
        ps = tab.witnesses(given, 3)
        if len(ps) < 8:
            return d.width, d.direct.word
        t = tab.text
        hits = list(ps)
        for width in range(4, len(given) + 1):
            y = given[-width]
            if y < 1:
                break
            hits = [p for p in hits if t[p - width + 1] == y]
            if len(hits) < 8:
                break
            counts = Counter(t[p + 1] for p in hits)
            z = min(counts, key=lambda k: (-counts[k], k))
            books = {bisect_right(self.mem.starts, p) for p in hits if t[p + 1] == z}
            if len(books) >= 2:
                d = d._replace(width=width, direct=Direct(z, counts[z], len(hits)))
        return d.width, d.direct.word


def tokenize(text: str) -> list[str]:
    """Use the same marks and paragraph boundary as the PG preparation."""
    paragraph = re.split(r"\n\s*\n", text.strip())[-1]
    return TOKEN.findall(paragraph.translate(str.maketrans("\u2018\u2019", "''")))


def trace(writer: Writer, d: Decision, pick: Option) -> str:
    """Describe the selected origin and the two counts producing the decision."""
    local = d.direct
    if not pick:
        return (
            f"local {d.width} ({local.hits}/{local.size})"
            if d.width
            else "direct +2 or abstain"
        )
    table = writer.c.table
    context = " ".join(table.words[t] if t > 0 else "?" for t in pick.span)
    side = "pending" if pick.age < 0 else f"closed {pick.age} back"
    return f"{side} [{context}] {pick.cell.hits}/{pick.cell.size}, local {local.hits}/{local.size}"


def show(source: str, rule: str, length: int, *, explain: bool) -> None:
    """Write through End or a caller-specified limit, including unknown spellings."""
    tokens = tokenize(source)
    if not tokens or length < 1:
        raise ValueError("Supply a nonempty paragraph and a positive length.")
    writer = Writer(Memory(Columns()))
    tab = writer.c.table
    given = tab.encode(tokens[-LIMIT:])
    result = []
    for _ in range(length):
        d = writer.step(given[-LIMIT:])
        selected = d.choices()[rule]
        t = word(d, selected)
        label = (tab.words[t] or "<End>") if t >= 0 else "<no witness>"
        if explain:
            print(label, trace(writer, d, selected))
        result.append(label)
        if t <= 0:
            break
        given.append(t)
    print(" ".join(result))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source")
    cli.add_argument("--rule", choices=RULES, default="joint")
    cli.add_argument("--length", type=int, default=6)
    cli.add_argument("--trace", action="store_true")
    args = cli.parse_args()
    show(args.source, args.rule, args.length, explain=args.trace)
