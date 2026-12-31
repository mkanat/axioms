"""Exchange complete statements with the common description checker."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.expand.inputs import Ids, Words


class Prompt(NamedTuple):
    """One unlabelled request."""

    number: int
    description: Ids
    prefix: Ids


def requests(path: Path) -> Iterator[Prompt]:
    """Read only the available positions in the request."""
    prior = -1
    with path.open(encoding="ascii") as data:
        for row in data:
            number, n, k, *words = map(int, row.split())
            if number <= prior or not n or not all(words) or len(words) != n + k:
                raise ValueError(f"Invalid input {number}")
            yield Prompt(number, tuple(words[:n]), tuple(words[n:]))
            prior = number


def vocabulary(index: Path, dest: Path) -> list[str]:
    """Spell out IDs for this writer only."""
    with (index / "words").open(encoding="utf-8") as stream:
        words = [s.rstrip("\n") for s in stream]
    if words[0]:
        raise ValueError("No End")
    with (dest / "unknown").open(encoding="utf-8") as stream:
        words.extend(s.rstrip("\n") for s in stream)
    return words


def keys(dest: Path) -> tuple[tuple[str, int], ...]:
    """Associate writer requests with their addresses for scoring after writing."""
    with (dest / "keys").open(encoding="ascii") as data:
        return tuple((s, int(j)) for s, j in (line.split() for line in data))


class Answer(NamedTuple):
    """Only explicit 'end' conveys a completed passage."""

    page: str
    cut: int
    status: str
    tokens: Words

    def render(self) -> str:
        """Write a line in the common format."""
        return f"{self.page}\t{self.cut}\t{self.status}\t{' '.join(self.tokens)}\n"


def answers(path: Path) -> Iterator[Answer]:
    """Read case-folded responses without reference text."""
    with path.open(encoding="utf-8") as data:
        for line in data:
            page, k, status, tokens = line.rstrip("\n").split("\t")
            if status not in {"pass", "end", "limit"} or (status == "pass" and tokens):
                raise ValueError(f"Invalid record for {page}")
            yield Answer(page, int(k), status, tuple(tokens.split()))
