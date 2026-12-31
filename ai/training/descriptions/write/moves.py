"""Inspect complete changes from a fixed donor, including concentration by wording."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from contextlib import ExitStack
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import Descriptions, Introductions
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.score import (
    Answer,
    Figures,
    articles,
    trial,
    verify,
    write,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.descriptions.write.score import (
        Words,
    )

METHODS = (
    "repeated",
    "shared",
    "shift",
    "donor",
    "reciprocal",
    "confirmed",
    "later",
    "consistent",
)


class Exchange(NamedTuple):
    """Two occurrences in one training article, a recipient and two widths."""

    x: int
    y: int
    d: int
    w: int
    v: int
    left: int
    right: int


class Source(NamedTuple):
    """An aligned training page and the description proposed from it."""

    page: int
    visible: int
    prior: int
    width: int
    extra: int
    reverse: int
    n: int
    moves: tuple[Exchange, ...]


def parse(row: str) -> Source:
    """Read seven integers per move in original description order."""
    fields = tuple(map(int, row.split()[1:]))
    if len(fields) != 7 + fields[6] * 7:
        raise ValueError(row)
    return Source(
        fields[0],
        fields[1],
        fields[2],
        fields[3],
        fields[4],
        fields[5],
        fields[6],
        tuple(Exchange(*fields[i : i + 7]) for i in range(7, len(fields), 7)),
    )


def splice(short: Words, p: Words, moves: tuple[Exchange, ...]) -> Words:
    """Independently apply complete exchanges, from last to first."""
    out = short
    for m in reversed(moves):
        out = out[: m.d] + p[m.x : m.x + m.w] + out[m.d + m.v :]
    return out


def by_page(rows: Iterator[str]) -> Iterator[tuple[int, Iterator[str]]]:
    """Group the candidate ledger without materializing a list per request."""
    return groupby(rows, key=lambda s: int(s.partition("\t")[0]))


def origin(lines: Iterator[str], p: Words, target: Words, data: Descriptions) -> Source:
    """Find the first actual source of the elected complete proposal."""
    height = None
    for line in lines:
        candidate = parse(line)
        if height is None:
            height = candidate.width
        if candidate.width != height:
            break
        short = data.text(candidate.page).casefold().split()
        if splice(tuple(short), p, candidate.moves) == target:
            return candidate
    raise ValueError("Missing winning proposal")


class Case(NamedTuple):
    """Collect one page where moving material changed the elected donor."""

    ordinal: int
    src: Source
    actual: Answer
    paragraph: Words
    responses: dict[str, Answer]

    @property
    def x(self) -> Words:
        """Keep every transferred Mass in output order."""
        return tuple(w for m in self.src.moves for w in self.paragraph[m.x : m.x + m.w])

    def frame(self) -> Words:
        """Replace each changed interval with one unambiguous empty symbol."""
        words = self.responses["donor"].words
        for m in reversed(self.src.moves):
            words = (*words[: m.d], "", *words[m.d + m.v :])
        return words

    def groups(self, unseen: set[str]) -> Iterable[str]:
        """Score all changes plus comparisons by the observed geometry."""
        moves = self.src.moves
        yield "changed"
        yield "single" if len(moves) == 1 else "several"
        if len(moves) == 1:
            m = moves[0]
            yield "same_width" if m.w == m.v else ("longer" if m.w > m.v else "shorter")
            yield "multiword" if m.w > 1 else "one_mass"
            yield "edge" if m.x == 0 or m.x + m.w == len(self.paragraph) else "interior"
            yield "short_support" if m.left + m.right < 6 else "long_support"
            if m.d == 0:
                yield "first"
            if m.d + m.v == len(self.responses["donor"].words):
                yield "last"
        if self.src.reverse:
            yield "reversible"
        else:
            yield "cannot_return"
        if any(w in unseen for w in self.x):
            yield "unseen_mass"
        if all(w.isalpha() for w in self.x):
            yield "letters"
        else:
            yield "with_other"
        d = self.actual.words
        if not any(
            d == self.paragraph[k : k + len(d)]
            for k in range(len(self.paragraph) - len(d) + 1)
        ):
            yield "outside"
        if (
            self.responses["repeated"] == self.responses["confirmed"]
            and self.responses["shared"] != self.responses["repeated"]
        ):
            yield "two_placements_changed_vote"


def check(case: Case, old: Words, short: Words) -> None:
    """Confirm physical positions against separately stored English spellings."""
    p = case.paragraph
    s = case.src
    if old[s.prior : s.prior + s.width] != p[s.visible : s.visible + s.width]:
        raise ValueError("Different aligned Collections")
    if case.responses["donor"] != Answer("end", short):
        raise ValueError("Underlying donor differs")
    if not s.moves:
        raise ValueError("Missing exchange")
    for m in s.moves:
        if short[m.d : m.d + m.v] != old[m.y : m.y + m.v]:
            raise ValueError("Missing prior use")
        if m.x + m.w > len(p) or m.d + m.v > len(short):
            raise ValueError("Partial exchange")


def changed(base: Path, split: str, *, pilot: bool = False) -> Iterator[Case]:
    """Resolve every changed donor from the original text after writing."""
    verify(base / f"{split}.blank.sha256")
    with ExitStack() as stack:
        evidence = stack.enter_context(
            (base / f"{split}.evidence.tsv").open(encoding="utf-8")
        )
        records = by_page(evidence)
        files: dict[str, TextIO] = {
            name: stack.enter_context(
                (base / f"{split}.{name}.blank.tsv").open(encoding="utf-8")
            )
            for name in METHODS
        }
        train = stack.enter_context(Descriptions("train"))
        prior = stack.enter_context(Introductions("train"))
        i, lines = next(records, (-1, iter("")))
        for page, (p, d) in enumerate(articles(split, pilot=pilot)):
            responses = trial(files, page, 0)
            if p and d and responses["repeated"] != responses["donor"]:
                if i != page:
                    raise ValueError("Changed page has no witness")
                src = origin(lines, p, responses["repeated"].words, train)
                case = Case(page, src, Answer("end", d), p, responses)
                check(
                    case,
                    tuple(prior.text(src.page).casefold().split()),
                    tuple(train.text(src.page).casefold().split()),
                )
                yield case
            if i == page:
                i, lines = next(records, (-1, iter("")))
        if i != -1:
            raise ValueError("Unused witnesses")


def measure(base: Path, split: str, *, pilot: bool = False) -> None:
    """Group exchanges independently by visible spelling and by donor template."""
    rows = list(changed(base, split, pilot=pilot))
    unseen = {w for row in rows for w in row.x}
    with (base / "index" / "words").open(encoding="utf-8") as f:
        unseen.difference_update(w.rstrip("\n") for w in f)
    panel: dict[tuple[str, str], Figures] = defaultdict(Figures)
    concentration: dict[str, Counter[Words]] = defaultdict(Counter)
    with (base / f"{split}.changed.tsv").open("w", encoding="utf-8", newline="") as f:
        table = csv.writer(f, delimiter="\t", lineterminator="\n")
        table.writerow(
            ["page", "donor", "n", "targets", "old_hit", "new_hit", "groups"]
        )
        for row in rows:
            old = row.responses["donor"]
            new = row.responses["repeated"]
            change = int(new == row.actual) - int(old == row.actual)
            concentration["recipient"][row.x] += change
            concentration["description_pattern"][row.frame()] += change
            names = list(row.groups(unseen))
            table.writerow(
                [
                    row.ordinal,
                    row.src.page,
                    row.src.n,
                    len(row.x),
                    int(old == row.actual),
                    int(new == row.actual),
                    ",".join(names),
                ]
            )
            for group in names:
                for method, value in row.responses.items():
                    panel[(group, method)].add(row.ordinal, row.actual, value, old)
    with (base / f"{split}.concentration.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        table = csv.writer(f, delimiter="\t", lineterminator="\n")
        table.writerow(
            ["group", "distinct", "up", "down", "net", "except_best", "except_ten"]
        )
        for key, data in concentration.items():
            v = data.values()
            net = sum(v)
            table.writerow(
                [
                    key,
                    len(data),
                    sum(x > 0 for x in v),
                    sum(x < 0 for x in v),
                    net,
                    net - max(0, *v),
                    net - sum(x for _, x in data.most_common(10) if x > 0),
                ]
            )
    write(base / f"{split}.moves.tsv", panel)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot is for dev only")
    measure(root(pilot=args.pilot), args.split, pilot=args.pilot)
