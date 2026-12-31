"""Check all proposed uses against independent plain text, including unlinked uses."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA, LINKS
from ai.training.alternates.heldout import Occurrences, disjoint, repeats
from ai.training.alternates.placement.offers import Item
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.alternates.contrast import Pair
    from ai.training.alternates.terms import Term

# (recipient, word, next word). -1 ignores the last column, 0 there means End.
type Sequence = tuple[int, int, int]


class Prediction(NamedTuple):
    """Each proposal keeps a trace to the first supporting occurrence."""

    word: int
    following: int
    votes: int
    row: int
    at: int
    ties: int

    def sequence(self, unit: int, length: int) -> Sequence:
        """Report abstentions as empty proposals."""
        if not self.word:
            return (unit, -1, -1)
        return (unit, self.word, self.following if length == 2 else -1)


class Written(NamedTuple):
    """Transfer from one candidate donor to one recipient."""

    eligible: bool
    fresh: Prediction
    bridge: Prediction


def assignments(folder: Path = DATA) -> list[Item]:
    """Recover the matched pairs in assignment order."""
    with (folder / "assignment").open(encoding="ascii") as f:
        items = [Item(*map(int, line.split())) for line in f]
    for x, y in zip(items[::2], items[1::2], strict=True):
        if x[:4] != y[2:4] + y[:2] or len(set(x[:4])) != 4:
            raise ValueError("Mismatched assignment")
    return items


def read(folder: Path = DATA) -> dict[Pair, Written]:
    """Read new uses proposed by the system in either role."""
    proposed = {}
    with (
        (folder / "donors").open(encoding="ascii") as donors,
        (folder / "placement").open(encoding="ascii") as lines,
    ):
        for task, line in zip(donors, lines, strict=True):
            x, y, allowed, *fields = map(int, line.split())
            if [x, y] != list(map(int, task.split())) or (x, y) in proposed:
                raise ValueError("Changed task or repeated donor")
            a, b = Prediction(*fields[:6]), Prediction(*fields[6:])
            for c in (a, b):
                if bool(c.word) != bool(c.votes) or bool(c.word) != bool(c.ties):
                    raise ValueError("Inconsistent votes")
            proposed[(x, y)] = Written(bool(allowed), a, b)
    return proposed


@dataclass(slots=True)
class Outcome:
    """Count each page once, and keep a trace to the first hit."""

    tokens: int = 0
    pages: int = 0
    row: int = -1
    offset: int = -1
    page: int = -1

    def see(self, page: int, row: int, offset: int) -> None:
        """Rows for each page are contiguous."""
        if not self.tokens:
            self.row, self.offset = row, offset
        self.tokens += 1
        if page != self.page:
            self.pages += 1
            self.page = page


def requests(predictions: dict[Pair, Written]) -> dict[Sequence, Outcome]:
    """Build the full request list, including an exposure count per recipient."""
    targets = {}
    for (x, _), r in predictions.items():
        targets[(x, 0, 0)] = Outcome()
        if r.fresh.word:
            targets[r.fresh.sequence(x, 1)] = Outcome()
            targets[r.fresh.sequence(x, 2)] = Outcome()
        if r.bridge.word:
            targets[r.bridge.sequence(x, 2)] = Outcome()
    return targets


def word_ids(targets: dict[Sequence, Outcome], folder: Path = DATA) -> dict[str, int]:
    """Only the requested training spellings can supply matches."""
    wanted = {i for _, w, z in targets for i in (w, z) if i > 0}
    with (folder / "words").open(encoding="utf-8") as f:
        ids = {s.rstrip("\n"): i for i, s in enumerate(f) if i in wanted}
    if len(ids) != len(wanted):
        raise ValueError("Missing follower spelling")
    return ids


def rows(split: str) -> Iterator[tuple[int, int, list[str]]]:
    """Skip exact training repeats and, for test, development repeats."""
    skip = repeats(split)
    with (
        (LINKS / f"{split}.ids").open(encoding="ascii") as ids,
        (LINKS / f"{split}.txt").open(encoding="utf-8") as f,
    ):
        for r, (page, text) in enumerate(zip(ids, f, strict=True)):
            if r not in skip:
                yield int(page), r, text.split()


def count(
    targets: dict[Sequence, Outcome],
    forms: list[Term],
    words: dict[str, int],
    incoming: Iterable[tuple[int, int, list[str]]],
) -> None:
    """Find all occurrences, respecting case, width and the end of each paragraph."""
    locator = Occurrences(forms, (u for u, w, z in targets if (w, z) == (0, 0)))
    for page, row, tokens in incoming:
        size = len(tokens)
        for u, i, stop in locator.locate(tokens):
            targets[(u, 0, 0)].see(page, row, i)
            if stop == size or (w := words.get(tokens[stop])) is None:
                continue
            if first := targets.get((u, w, -1)):
                first.see(page, row, i)
            z = words.get(tokens[stop + 1]) if stop + 1 < size else 0
            if z is not None and (two := targets.get((u, w, z))):
                two.see(page, row, i)


def run(split: str) -> None:
    """Keep successes and failures for every attempted continuation."""
    disjoint(split)
    tasks = requests(read())
    count(tasks, registry(), word_ids(tasks), rows(split))
    with (DATA / f"{split}.placement").open("w", encoding="ascii") as f:
        for key, r in sorted(tasks.items()):
            print(*key, r.tokens, r.pages, r.row, r.offset, file=f)
    print(
        split, len(tasks), "checks", sum(r.pages > 0 for r in tasks.values()), "found"
    )


def outcomes(split: str) -> dict[Sequence, Outcome]:
    """Reopen the exact scores without any destination labels."""
    observed = {}
    with (DATA / f"{split}.placement").open(encoding="ascii") as f:
        for line in f:
            x, w, z, *fields = map(int, line.split())
            observed[(x, w, z)] = Outcome(*fields)
    return observed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
