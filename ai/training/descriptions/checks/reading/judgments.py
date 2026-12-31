"""Collect judgments anonymously and enforce two distinct readings per text."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.reading.draw import Page
    from ai.training.descriptions.checks.reading.inputs import Proposal
    from ai.training.descriptions.checks.reading.packets import Group, Ticket


class Judgment(NamedTuple):
    """One form, subject and evidence rating."""

    form: int
    subject: int
    evidence: int

    def accept(self) -> bool:
        """Require a natural form, informative description and complete support."""
        return self == (1, 2, 2)


def parse(ticket: str, text: str) -> Judgment:
    """Reject extra fields or values outside the rubric."""
    k, form, subject, evidence = text.split("\t")
    if (
        k != ticket
        or form not in {"0", "1"}
        or subject not in {"0", "1", "2"}
        or evidence not in {"0", "1", "2"}
    ):
        raise ValueError(f"Invalid rating near {ticket}")
    return Judgment(int(form), int(subject), int(evidence))


def collect(groups: Sequence[Sequence[Ticket]], folder: Path) -> str:
    """Check every reader file against the issued tickets, including row order."""
    table = ["reader\tticket\tform\tsubject\tevidence\n"]
    for j, group in enumerate(groups):
        lines = (folder / f"r{j}.tsv").read_text(encoding="utf-8").splitlines()
        for ticket, line in zip(group, lines, strict=True):
            parse(ticket.key, line)
            table.append(f"{j}\t{line}\n")
    return "".join(table)


def recover(groups: Sequence[Sequence[Ticket]], data: str) -> dict[str, Judgment]:
    """Revalidate the archived answer sheet against fresh assignments."""
    header, *lines = data.splitlines()
    if header != "reader\tticket\tform\tsubject\tevidence":
        raise ValueError("Wrong rating columns")
    table = {}
    tickets = (t for q in groups for t in q)
    for card, row in zip(tickets, lines, strict=True):
        j, line = row.split("\t", 1)
        if j != str(card.reader) or card.key in table:
            raise ValueError(f"Bad ticket at {card.key}")
        table[card.key] = parse(card.key, line)
    return table


class Verdict(NamedTuple):
    """Repeated labels on a page share the same readings but retain their state."""

    proposal: Proposal
    readers: tuple[int, ...]
    values: tuple[Judgment, ...]

    def yes(self) -> int:
        """Count direct endorsements only on complete answers."""
        return sum(v.accept() for v in self.values) if self.proposal.complete() else 0

    def strict(self) -> bool:
        """Require an explicit End and full marks from both readers."""
        return self.yes() == 2


class Trial(NamedTuple):
    """One set of proposals with all readings attached."""

    page: Page
    options: dict[str, Verdict]

    def audience(self) -> set[int]:
        """All readers who saw this paragraph."""
        return {r for option in self.options.values() for r in option.readers}

    def distinct(self) -> list[Verdict]:
        """Share readings across aliases without inflating agreement counts."""
        return list(
            {x.proposal.text: x for x in self.options.values() if x.values}.values()
        )


def combine(
    pages: Sequence[Page],
    groups: Sequence[Sequence[Ticket]],
    judgments: Mapping[str, Judgment],
) -> list[Trial]:
    """Attach all anonymous readings and count every abstention."""
    cards: dict[Group, list[Ticket]] = defaultdict(list)
    for group in groups:
        for card in group:
            cards[(card.page, card.proposal)].append(card)
    out = []
    for page in pages:
        options = {}
        for role, proposal in page.options.items():
            matches = cards[(page.article.page, proposal.text)]
            readers = tuple(t.reader for t in matches)
            expected = 2 if proposal.text else 0
            if len(readers) != expected or len(set(readers)) != expected:
                raise ValueError(
                    "Need two independent readings for each displayed text"
                )
            options[role] = Verdict(
                proposal, readers, tuple(judgments[t.key] for t in matches)
            )
        out.append(Trial(page, options))
    return out
