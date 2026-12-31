"""Inspect both judgments on a label before attributing it to either article."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.identity.packets import options
from ai.training.descriptions.checks.reading.judgments import Judgment, parse

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.reading.identity.draw import Pair
    from ai.training.descriptions.checks.reading.identity.packets import Ticket
    from ai.training.descriptions.checks.reading.inputs import Proposal

HEADER = "reader\tticket\tform\ta_subject\ta_evidence\tb_subject\tb_evidence"
type Reading = tuple[Judgment, Judgment]


def parse_pair(ticket: str, line: str) -> Reading:
    """Check the six required fields in the order shown to this reader."""
    code, form, a, b, c, d = line.split("\t")
    return (
        parse(ticket, f"{code}\t{form}\t{a}\t{b}"),
        parse(ticket, f"{code}\t{form}\t{c}\t{d}"),
    )


def collect(groups: Sequence[Sequence[Ticket]], folder: Path) -> str:
    """Accept exactly one response to each ticket in its original order."""
    table = [HEADER + "\n"]
    for i, g in enumerate(groups):
        lines = (folder / f"r{i}.tsv").read_text(encoding="utf-8").splitlines()
        for card, line in zip(g, lines, strict=True):
            parse_pair(card.code, line)
            table.append(f"{i}\t{line}\n")
    return "".join(table)


def recover(groups: Sequence[Sequence[Ticket]], data: str) -> dict[str, Reading]:
    """Recover in display order, with all role identities still withheld."""
    header, *lines = data.splitlines()
    if header != HEADER:
        raise ValueError("Unexpected column names")
    readings = {}
    tickets = (c for g in groups for c in g)
    for card, row in zip(tickets, lines, strict=True):
        j, line = row.split("\t", 1)
        if str(card.reader) != j or card.code in readings:
            raise ValueError(f"Wrong reading near {card.code}")
        readings[card.code] = parse_pair(card.code, line)
    return readings


class Side(NamedTuple):
    """Two opinions on each displayed paragraph, aligned to the writer's choice."""

    proposal: Proposal
    yes: int
    other: int
    margin: int

    def grounded(self) -> bool:
        """Require complete text accepted twice on the intended paragraph."""
        return self.proposal.complete() and self.yes == 2

    def unique(self) -> bool:
        """Exclude even one endorsement for the opposite article."""
        return self.grounded() and not self.other

    def lexical(self) -> bool:
        """Count lexical ties as failures, as well as unfinished answers."""
        return self.proposal.complete() and self.margin > 0


class Decision(NamedTuple):
    """Keep a pair intact throughout scoring."""

    a: Side
    b: Side

    def attributed(self) -> bool:
        """Require both texts to distinguish both subjects in opposite directions."""
        return self.a.unique() and self.b.unique()

    def lexical(self) -> bool:
        """Compare to the fixed rule of more distinct words repeated literally."""
        return self.a.lexical() and self.b.lexical()


class Item(NamedTuple):
    """A pair with all anonymous readings returned to its canonical order."""

    pair: Pair
    judges: set[int]
    ratings: dict[str, tuple[Reading, Reading]]
    decisions: dict[str, Decision]


def _align(
    pair: Pair, table: Mapping[str, tuple[Reading, Reading]]
) -> dict[str, Decision]:
    paragraphs = [set(a.text.casefold().split()) for a in pair.sides()]

    def decide(side: int, choice: Proposal) -> Side:
        other = 1 - side
        words = set(choice.text.split())
        difference = len(paragraphs[side] & words) - len(paragraphs[other] & words)
        if not choice.text:
            return Side(choice, 0, 0, 0)
        readings = table[choice.text]
        return Side(
            choice,
            sum(r[side].accept() for r in readings),
            sum(r[other].accept() for r in readings),
            difference,
        )

    return {
        k: Decision(decide(0, a), decide(1, b)) for k, (a, b) in options(pair).items()
    }


def combine(
    pairs: Sequence[Pair],
    groups: Sequence[Sequence[Ticket]],
    data: Mapping[str, Reading],
) -> list[Item]:
    """Undo the display permutation once and verify both orientations are present."""
    results: dict[int, dict[str, dict[int, Reading]]] = defaultdict(dict)
    participants: dict[int, set[int]] = defaultdict(set)
    for g in groups:
        for card in g:
            result = results[card.pair].setdefault(card.text, {})
            readers = participants[card.pair]
            if card.reverse in result or card.reader in readers:
                raise ValueError("Repeated display")
            readers.add(card.reader)
            first, last = data[card.code]
            result[card.reverse] = (last, first) if card.reverse else (first, last)
    out = []
    for p in pairs:
        table = {s: (v[0], v[1]) for s, v in results[p.number].items()}
        out.append(Item(p, participants[p.number], table, _align(p, table)))
    return out
