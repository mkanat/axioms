"""Judge direct co-placement separately from isolated page evidence."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA
from ai.training.alternates.discovery import Count, distinct
from ai.training.alternates.judge import doubles
from ai.training.alternates.layout.observe import FOLDER, select
from ai.training.alternates.nominate import Winner
from ai.training.alternates.references import confirmed
from ai.training.alternates.terms import registry, strict

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.alternates.terms import Term


RULES = ("transfer", "opening", "reverse", "position", "literal")


class Prediction(NamedTuple):
    """Origin, spelling restriction, comparison, direction and proposed partner."""

    unit: int
    level: int
    method: str
    role: int
    choice: Winner


def predictions(forms: list[Term], folder: Path = FOLDER) -> Iterator[Prediction]:
    """Compare literal equality with and without direct positional evidence."""
    primary = select(folder).first
    by_initials: dict[int, list[int]] = defaultdict(list)
    with (folder / "equal").open(encoding="ascii") as f:
        for line in f:
            x, y = map(int, line.split())
            if not distinct(forms[x], forms[y]):
                continue
            yield Prediction(x, 0, "spelling", primary, Winner(y, 1, 1))
            by_initials[y].append(x)
    for y, options in sorted(by_initials.items()):
        who = options[0] if len(options) == 1 else -1
        yield Prediction(y, 0, "spelling", 1 - primary, Winner(who, 1, len(options)))
    with (folder / "predictions").open(encoding="ascii") as f:
        for line in f:
            u, level, index, role, v, n, ties = map(int, line.split())
            method = RULES[index]
            if method == "literal" and (" " in forms[u].text) != (role == primary):
                continue
            if (v >= 0) != (ties == 1) or n < 1 or ties < 1:
                raise ValueError("Invalid direct offer")
            if v >= 0 and not (strict if level else distinct)(forms[u], forms[v]):
                raise ValueError("Invalid spelling restriction")
            yield Prediction(u, level, method, role, Winner(v, n, ties))


def initial_match(a: Term, b: Term) -> bool:
    """Explicitly check the forbidden shortcut after removing capitalization."""
    return (
        " " in a.text
        and "".join(w[0] for w in a.text.split()).casefold() == b.text.casefold()
    )


class Review:
    """Apply the editorial comparison only after the layout search has finished."""

    def __init__(self, split: str) -> None:
        """Open the references and the separate audit of discovery participants."""
        self.forms = registry()
        self.labels = confirmed(split)
        with (FOLDER / "used").open(encoding="ascii") as f:
            self.used = {u for line in f for u in map(int, line.split())}
        self.counts: dict[tuple[int, str, int, str], Count] = defaultdict(Count)

    def groups(self, p: Prediction) -> Iterator[str]:
        """Keep recurrence thresholds and stronger checks on transfer."""
        yield "all"
        if p.method == "spelling":
            return
        if p.choice.score >= 2:
            yield "twice"
        if p.choice.score >= 5:
            yield "five"
        u, v = p.unit, p.choice.partner
        if v < 0 or p.method not in RULES[:3]:
            return
        x, y = self.forms[u], self.forms[v]
        if initial_match(x, y) or initial_match(y, x):
            raise ValueError("Reused initial equality in transfer")
        if p.level and p.method == "transfer":
            if u not in self.used and v not in self.used:
                yield "unused"
            if x.text.islower() and y.text.islower():
                yield "lowercase"
            if doubles(x.letters).isdisjoint(doubles(y.letters)):
                yield "no_letter_pairs"
            if set(x.letters).isdisjoint(y.letters):
                yield "no_letters"

    def observe(self, p: Prediction, out: TextIO) -> None:
        """Keep individual checks in scratch space for reproducible examples."""
        u, v = p.unit, p.choice.partner
        for group in self.groups(p):
            self.counts[(p.level, p.method, p.role, group)].observe(
                self.labels, u, p.choice
            )
        if (
            u in self.labels
            and v in self.labels
            and self.labels[u].separate(self.labels[v])
        ):
            x, y = self.labels[u], self.labels[v]
            print(
                p.level,
                p.method,
                p.role,
                p.choice.score,
                u,
                v,
                x.target,
                y.target,
                len(x.pages),
                len(y.pages),
                self.forms[u].text,
                self.forms[v].text,
                sep="\t",
                file=out,
            )


def run(split: str) -> None:
    """Print each denominator, agreement count and number of different destinations."""
    result = Review(split)
    with (DATA / f"{split}.direct").open("w", encoding="utf-8") as out:
        for p in predictions(result.forms):
            result.observe(p, out)
    print(
        "level method role group ties issued verified same targets verified2 same2 targets2"
    )
    for key, c in sorted(result.counts.items()):
        print(*key, *c.report())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
