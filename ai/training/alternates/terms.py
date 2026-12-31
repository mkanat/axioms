"""Keep each exact Mass separate, and expose its spelling solely for controls."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA

if TYPE_CHECKING:
    from pathlib import Path


class Term(NamedTuple):
    """An observed spelling with training token and document exposures."""

    text: str
    tokens: int
    pages: int

    @property
    def letters(self) -> str:
        """Concatenate case-folded symbols for a conservative comparison."""
        return self.text.casefold().replace(" ", "")

    def groups(self) -> set[str]:
        """Keep literal letter runs, allowing runs across word boundaries."""
        s = self.letters
        return {s[i : i + 3] for i in range(len(s) - 2)}


def registry(folder: Path = DATA) -> list[Term]:
    """Read the distinct candidates without loading unused vocabulary entries."""
    with (folder / "terms").open(encoding="utf-8") as f:
        rows = [s.rstrip("\n").split("\t") for s in f]
    return [Term(t, int(n), int(p)) for t, n, p in rows]


def create(folder: Path) -> None:
    """Keep one deterministic numbering for words and three-letter Collections."""
    with (folder / "inventory").open(encoding="ascii") as f:
        units = [tuple(map(int, s.split())) for s in f]
    selected = {u for row in units for u in row[:3] if u}
    with (folder / "words").open(encoding="utf-8") as f:
        words = {i: w.rstrip("\n") for i, w in enumerate(f) if i in selected}
    vocabulary: dict[str, int] = {}
    runs: dict[str, int] = {}
    with (
        (folder / "terms").open("w", encoding="utf-8") as names,
        (folder / "spelling").open("w", encoding="ascii") as letters,
    ):
        for a, b, c, n, p in units:
            s = " ".join(words[i] for i in (a, b, c) if i)
            t = Term(s, n, p)
            print(*t, sep="\t", file=names)
            ids = [
                vocabulary.setdefault(w, len(vocabulary) + 1)
                for w in s.casefold().split()
            ]
            groups = sorted(
                runs.setdefault(w, len(runs) + 1) for w in sorted(t.groups())
            )
            print(
                *(ids + [0] * (3 - len(ids))),
                len(t.letters),
                len(groups),
                *groups,
                file=letters,
            )


def strict(x: Term, y: Term) -> bool:
    """Reject shared words, short full forms and shared three-letter runs."""
    return (
        len(x.letters) >= 4
        and len(y.letters) >= 4
        and set(x.text.casefold().split()).isdisjoint(y.text.casefold().split())
        and x.groups().isdisjoint(y.groups())
    )
