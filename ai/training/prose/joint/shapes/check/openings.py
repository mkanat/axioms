"""Recover every pilot opening and tied choice from the original paragraph rows."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

type Words = tuple[int, ...]
END = 0
SILENT = -1


class Choice(NamedTuple):
    """One tied next Mass and the earliest site surviving five more ballots."""

    mass: int
    witness: int


class Opening(NamedTuple):
    """The longest exact ending and the three literal next-Mass decisions."""

    width: int
    one: int
    short: int
    three: int
    votes: int
    options: tuple[Choice, ...]


class Turn(NamedTuple):
    """One independent visible prefix, with separate scoring information."""

    request: int
    visible: Words
    opening: Opening
    article: int
    clear: bool
    truth: int


class Ballot(NamedTuple):
    """Sites incident to one exact ending in original training order."""

    sites: list[int]
    pages: int
    counts: Counter[int]
    tied: Words


def read(directory: Path, split: str, ids: dict[str, int]) -> list[tuple[int, Words]]:
    """Assign IDs at first use, keeping empty text reserved for End."""
    with (
        (directory / f"{split}.txt").open(encoding="utf-8") as text,
        (directory / f"{split}.ids").open(encoding="ascii") as pages,
    ):
        return [
            (
                int(page),
                tuple(ids.setdefault(w, len(ids)) for w in row.casefold().split()),
            )
            for page, row in zip(pages, text, strict=True)
        ]


def winner(text: list[int], origins: list[int], y: int) -> Choice:
    """Follow each next column from all training sites offering y."""
    surviving = [p for p in origins if text[p + 1] == y]
    for j in range(2, 7):
        if not text[surviving[0] + j - 1] or len(surviving) == 1:
            break
        votes = Counter(text[p + j] for p in surviving)
        best = max(votes, key=votes.__getitem__)
        surviving = [p for p in surviving if text[p + j] == best]
    return Choice(y, surviving[0])


class Index:
    """Construct a fresh two-position directory. Look farther back by inspection."""

    def __init__(
        self,
        examples: Sequence[tuple[int, Words]],
        targets: Sequence[tuple[int, Words]],
    ) -> None:
        """Keep only requested one- and two-position endings, including repetitions."""
        requested = {row[i : i + 2] for _, row in targets for i in range(len(row) - 1)}
        self.text = [END, END]
        self.pages = [-1, -1]
        groups: dict[Words, list[int]] = defaultdict(list)
        for article, row in examples:
            for i, w in enumerate(row):
                groups[(w,)].append(len(self.text))
                if i and (pair := row[i - 1 : i + 1]) in requested:
                    groups[pair].append(len(self.text))
                self.text.append(w)
                self.pages.append(article)
            self.text.append(END)
            self.pages.append(article)
        self.short = {seq: self.vote(sites) for seq, sites in groups.items()}

    def vote(self, sites: list[int]) -> Ballot:
        """First occurrence order resolves ties between equal counts."""
        votes = Counter(self.text[p + 1] for p in sites)
        top = max(votes.values())
        tied = tuple(y for y, n in votes.items() if n == top)
        return Ballot(sites, len({self.pages[p] for p in sites}), votes, tied)

    def decide(self, prefix: Words) -> Opening:
        """Extend every eligible placement until the next Mass cannot agree."""
        ballots: list[Ballot] = []
        for width in range(1, len(prefix) + 1):
            if width <= 2:
                available = self.short.get(prefix[-width:])
                if available is None:
                    break
                ballots.append(available)
            else:
                matching = [
                    p
                    for p in ballots[-1].sites
                    if self.text[p - width + 1] == prefix[-width]
                ]
                if not matching:
                    break
                ballots.append(self.vote(matching))
        if not ballots:
            return Opening(0, SILENT, SILENT, SILENT, 0, ())
        main = ballots[-1]
        three = next((b.tied[0] for b in reversed(ballots) if b.pages >= 3), SILENT)
        short = max(
            main.tied, key=lambda y: tuple(t.counts[y] for t in reversed(ballots))
        )
        choices: tuple[Choice, ...] = ()
        if (
            len(prefix) >= 5
            and len(ballots) < 5
            and len(main.sites) <= 256
            and len(main.tied) > 1
        ):
            choices = tuple(winner(self.text, main.sites, y) for y in main.tied)
        first = main.tied[0]
        return Opening(len(ballots), first, short, three, main.counts[first], choices)


def turns(index: Index, targets: Sequence[tuple[int, Words]]) -> list[Turn]:
    """Find every opening before consulting remaining text or marking clear rows."""
    result: list[Turn] = []
    for page, row in targets:
        decisions = [index.decide(row[:i]) for i in range(1, len(row) + 1)]
        clear = decisions[-1].width < len(row) and max(x.width for x in decisions) < 32
        for i, answer in enumerate(decisions, 1):
            truth = row[i] if i < len(row) else END
            visible = row[max(0, i - 5) : i]
            result.append(Turn(len(result), visible, answer, page, clear, truth))
    return result
