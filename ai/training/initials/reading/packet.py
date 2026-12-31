"""Select article positions and conceal the origins of their proposed continuations."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.collect import compress
from ai.training.initials.discover import WORK
from ai.training.initials.inventory import following, omissions, project
from ai.training.initials.novel import labels
from ai.training.initials.scan import END, MARK
from ai.training.initials.score import records
from ai.training.initials.write import load

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.score import Row
    from ai.training.initials.write import Table

FOLDER = Path("tmp/symbols/initial-reading")
METHODS = ("prefer", "literal", "skip", "equal", "reverse", "author")
RIDES = ("a", "b")
N = {"test": 48, "dev": 8}
TAKE_DEV = 40


def key(text: str) -> str:
    """Use independent constant prefixes when choosing, assigning and ordering."""
    return sha256(text.encode()).hexdigest()


class Display(NamedTuple):
    """One opening and two following positions with their original spellings."""

    left: Words
    ending: str

    def digest(self) -> str:
        """Identify the exact pair without revealing an article or method."""
        return key(" ".join(self.left) + "\t" + self.ending)[:20]

    def line(self, i: int) -> str:
        """Expose just the local row number and the same text for every reader."""
        hint = " ".join(f"[{j}]{word}" for j, word in enumerate(self.left, 1))
        return f"{i:03}\t{hint} {MARK}\t{self.ending or '<no-output>'}\n"

    def short(self) -> bool:
        """Check for a single uppercase abbreviation candidate and closing mark."""
        a, _, b = self.ending.partition(" ")
        return (
            b == END
            and 2 <= len(a) <= 7
            and a.isascii()
            and a.isalpha()
            and a.isupper()
        )


class Case(NamedTuple):
    """One selected opportunity, including every proposal even if two coincide."""

    page: str
    row: int
    column: int
    begin: int
    clear: bool
    choices: dict[str, Display]


def choose(rows: Iterable[Row], folded: set[str]) -> tuple[int, list[Row]]:
    """Choose one opening in each eligible article without using the continuation."""
    best: dict[str, tuple[str, Row]] = {}
    count = 0
    for row in rows:
        out = row.outputs
        if out["pair.#prefer"] != "1" or out["revised"] in folded:
            continue
        position = row.location
        count += 1
        page = position.page
        rank = key(f"visible/{page}/{position.row}/{position.col}")
        if page not in best or rank < best[page][0]:
            best[page] = (rank, row)
    return count, [
        best[k][1] for k in sorted(best, key=lambda page: key("article/" + page))
    ]


def case(row: Row, skip: set[str], rules: Table) -> Case:
    """Check predictions against their two controls and recover the inferred start."""
    place = row.location
    e = row.example
    out = row.outputs
    mask = rules[project(e.prior, skip).revised].text
    letters = compress(e.prior, mask)
    direct = out["pair.literal"]

    def end(x: str) -> str:
        return x + " " + END if x else direct

    if not letters or letters != out["revised"]:
        raise ValueError("Recovered positions do not match the emitted spelling")
    if (
        out["pair.prefer"] != end(letters)
        or out["pair.skip"] != end(out["skip"])
        or out["pair.equal"] != end(out["simple"])
        or out["pair.reverse"] != end(letters[::-1])
    ):
        raise ValueError("Unexpected proposal")
    choices = {
        m: Display(
            e.prior, following(e.later, 2) if m == "author" else out["pair." + m]
        )
        for m in METHODS
    }
    return Case(
        place.page,
        place.row,
        place.col,
        1 + len(e.prior) - len(mask),
        "clear" in place.groups,
        choices,
    )


def cases(split: str) -> list[Case]:
    """Take every eligible article in the main run and a small development pilot."""
    _, folded = labels()
    count, rows = choose(records(split), folded)
    print(split, count, "opportunities", len(rows), "articles")
    if split == "dev":
        rows = rows[:TAKE_DEV]
    skip = omissions()
    rules = load(WORK / "revised.rules", None)
    result = [case(row, skip, rules) for row in rows]
    print(
        len(result),
        "positions",
        len({c.choices["prefer"].left for c in result}),
        "distinct hints",
    )
    return result


def distinct(sample: Iterable[Case]) -> set[Display]:
    """Share a judgment only for an identical displayed hint and continuation."""
    items = {d for c in sample for d in c.choices.values()}
    if len(items) != len({d.digest() for d in items}):
        raise ValueError("Duplicate display digest")
    return items


def divide(items: set[Display], ride: str, count: int) -> dict[str, list[Display]]:
    """Keep all continuations of the same opening in different sessions."""
    group: dict[Words, list[Display]] = defaultdict(list)
    for d in items:
        group[d.left].append(d)
    batches: dict[str, list[Display]] = {f"{ride}{i:02}": [] for i in range(count)}
    for hint in sorted(
        group, key=lambda h: (-len(group[h]), key("place/" + ride + " " + " ".join(h)))
    ):
        choices = sorted(
            group[hint], key=lambda d: key("assign/" + ride + "/" + d.digest())
        )
        if len(choices) > count:
            raise ValueError("Too few sessions")
        receivers = sorted(
            batches,
            key=lambda b: (len(batches[b]), key("slot/" + b + " " + " ".join(hint))),
        )
        for task, code in zip(choices, receivers, strict=False):
            batches[code].append(task)
    for code, assignments in batches.items():
        assignments.sort(key=lambda d: key("order/" + code + "/" + d.digest()))
    return batches


def packets(items: set[Display], split: str) -> Iterator[tuple[str, list[Display]]]:
    """Require that each proposal is shown once in each independent assignment."""
    for ride in RIDES:
        batches = divide(items, ride, N[split])
        if Counter(d for g in batches.values() for d in g) != Counter(items):
            raise ValueError("Incomplete packets")
        for batch in batches.values():
            if len({d.left for d in batch}) != len(batch):
                raise ValueError("Repeated hint")
        yield from batches.items()


def render(items: list[Display]) -> str:
    """Assign consecutive numbers independently in each session."""
    return "".join(d.line(i) for i, d in enumerate(items, 1))


def make(split: str) -> None:
    """Write blinded packets only into ignored storage."""
    items = distinct(cases(split))
    work = FOLDER / split
    work.mkdir(parents=True, exist_ok=True)
    sizes = Counter()
    for code, tasks in packets(items, split):
        sizes[len(tasks)] += 1
        (work / (code + ".tsv")).write_text(render(tasks), encoding="utf-8")
    print(len(items), "displays", len(items) * 2, "judgments", sizes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=N, default="dev")
    make(parser.parse_args().split)
