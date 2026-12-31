"""Offer a single candidate for two paragraphs and reverse the second display."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.draw import PUBLISHER, order
from ai.training.descriptions.checks.reading.inputs import ROLES as WRITERS
from ai.training.descriptions.checks.reading.inputs import Proposal

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.reading.draw import Key
    from ai.training.descriptions.checks.reading.identity.draw import Pair

ROLES = (PUBLISHER, *(r.name for r in WRITERS))
CARDS = 40
type Choice = tuple[Proposal, Proposal]


def options(p: Pair) -> dict[str, Choice]:
    """Keep the role of each alternative in the private file only."""
    a, b = p.sides()
    return {
        k: (Proposal("end", a.label), Proposal("end", b.label))
        if k == PUBLISHER
        else (a.methods[k], b.methods[k])
        for k in ROLES
    }


def distinct(p: Pair) -> list[str]:
    """One candidate per distinct nonempty wording, whichever label it carries."""
    return sorted({r.text for pair in options(p).values() for r in pair if r.text})


class Ticket(NamedTuple):
    """The reply will be bound to this specific orientation."""

    code: str
    reader: int
    pair: int
    reverse: int
    text: str

    def card(self, p: Pair) -> str:
        """Present both full paragraphs and one possible description."""
        items = p.sides()
        return (
            json.dumps(
                (
                    self.code,
                    items[self.reverse].text,
                    items[1 - self.reverse].text,
                    self.text,
                )
            )
            + "\n"
        )


def assign(split: str, pairs: Sequence[Pair]) -> list[list[Ticket]]:
    """Show at most one candidate per reader across an entire frame."""
    tasks: dict[Key, list[tuple[int, str]]] = defaultdict(list)
    for p in pairs:
        tasks[p.words].extend((p.number, t) for t in distinct(p))
    sizes = [2 * len(v) for v in tasks.values()]
    n = max(max(sizes, default=0), (sum(sizes) + CARDS - 1) // CARDS)
    groups: list[list[Ticket]] = [[] for _ in range(n)]
    lengths = [0] * n
    for frame in sorted(tasks, key=lambda f: order("pair shuffle", split, *f)):
        occupancy = sorted(
            range(n),
            key=lambda i: (
                len(groups[i]),
                lengths[i],
                order("pair reader", split, *frame, i),
            ),
        )
        for k, s in sorted(tasks[frame], key=lambda t: order("pair order", split, *t)):
            swap = int(order("pair flip", split, k, s), 16) % 2
            for reverse in (swap, 1 - swap):
                i = occupancy.pop(0)
                code = order("pair code", split, i, k, s)[:12]
                groups[i].append(Ticket(code, i, k, reverse, s))
                lengths[i] += sum(len(a.text) for a in pairs[k].sides()) + len(s)
    for g in groups:
        g.sort(key=lambda t: order("pair display", split, t.code))
    return groups


def verify(pairs: Sequence[Pair], groups: Sequence[Sequence[Ticket]]) -> None:
    """Check opposite presentations, distinct roles, identities and reader isolation."""
    rows = [a for pair in pairs for a in pair.sides()]
    if (
        len({a.key() for a in rows}) != len(rows)
        or len({a.page for a in rows}) != len(rows)
        or len({a.text.casefold() for a in rows}) != len(rows)
    ):
        raise ValueError("Repeated article in paired readings")
    expected = Counter(
        (p.number, t, rev) for p in pairs for t in distinct(p) for rev in (0, 1)
    )
    shown = Counter()
    issued = set()
    for i, g in enumerate(groups):
        if not 0 < len(g) <= CARDS:
            raise ValueError("Unexpected packet size")
        seen = set()
        for t in g:
            frame = pairs[t.pair].words
            if t.reader != i or frame in seen or t.code in issued:
                raise ValueError("Repeated frame or code")
            seen.add(frame)
            issued.add(t.code)
            shown[(t.pair, t.text, t.reverse)] += 1
    if expected != shown:
        raise ValueError("Missing or altered candidate")


def material(
    pairs: Sequence[Pair], groups: Sequence[Sequence[Ticket]]
) -> Iterator[tuple[str, str]]:
    """Keep a private map of all source roles and directions."""
    verify(pairs, groups)
    mapping = ["code\treader\tpair\treverse\torigins\n"]
    records = ["pair\tpanel\ta\tb\ti\tj\tleft\tright\tslot\n"]
    for p in pairs:
        a, b = p.sides()
        c = p.contrast
        fields = (
            p.number,
            p.name,
            a.index,
            b.index,
            c.i,
            c.j,
            c.left,
            c.right,
            p.words.index(""),
        )
        records.append("\t".join(map(str, fields)) + "\n")
    for i, g in enumerate(groups):
        yield f"p{i}.jsonl", "".join(t.card(pairs[t.pair]) for t in g)
        for t in g:
            origins = [
                f"{role}.{side}.{answer.state}"
                for role, group in options(pairs[t.pair]).items()
                for side, answer in enumerate(group)
                if answer.text == t.text
            ]
            mapping.append(
                f"{t.code}\t{i}\t{t.pair}\t{t.reverse}\t{','.join(origins)}\n"
            )
    yield "private.tsv", "".join(mapping)
    yield "pairs.tsv", "".join(records)
