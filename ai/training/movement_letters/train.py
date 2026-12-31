"""Count question movements after replacing the old spaces with inferred cuts."""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.cuts import METHODS, Rule, units
from ai.training.movement_letters.motions import MIN_ROW, WORK, signs
from ai.training.questions.discover import MIN_MOVE, PREFIX, Frame, cuts
from ai.training.questions.run import Observations, Transfer

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.questions.panel import Words

type Data = list[tuple[Words, str]]


def sample(rule: Rule) -> tuple[Data, Data]:
    """Hold the training spellings and selected source IDs fixed across divisions."""
    statements: Data = []
    questions: Data = []
    seen: set[str] = set()
    rows = units("train", given=rule.name == "given")
    with (DEST / "train.ids").open(encoding="ascii") as ids:
        for row, mark, uid in zip(rows, signs("train"), ids, strict=True):
            if not mark:
                continue
            key = mark + "".join(row)
            if len(key) <= MIN_ROW or key in seen:
                continue
            seen.add(key)
            section = statements if mark == "." else questions
            section.append((tuple(map(sys.intern, rule.apply(row))), uid.strip()))
    return statements, questions


def align(statements: Data, questions: Data) -> Iterator[tuple[Frame, str, str]]:
    """Index H A Y T by A and T, then place each A X T against it."""
    heads: dict[tuple[Words, Words], list[tuple[str, str, str]]] = defaultdict(list)
    for row, uid in questions:
        for a, y, t in cuts(row[1:], split=False):
            heads[(a, t)].append((row[0], y, uid))
    for row, left in statements:
        for a, x, t in cuts(row, split=False):
            for h, y, right in heads.get((a, t), ()):
                if x == y and (x or len(a) > 1):
                    continue
                yield Frame(a, x, h, y, t), left, right


def places(statements: Data, moves: set[str], folder: Path) -> None:
    """Retain counts of the units beside movers and their opening Collections."""
    frequency: Counter[str] = Counter()
    before: Counter[str] = Counter()
    after: Counter[str] = Counter()
    concerns: Counter[Words] = Counter()
    lengths = list(range(1, PREFIX + 1))
    for row, _ in statements:
        frequency.update(row)
        for i in lengths:
            if len(row) > i and row[i] in moves:
                concerns[row[:i]] += 1
        for x, y in pairwise(row):
            if x in moves:
                after[y] += 1
            if y in moves:
                before[x] += 1
    totals: Counter[Words] = Counter()
    for row, _ in statements:
        for i in lengths:
            if len(row) > i and row[:i] in concerns:
                totals[row[:i]] += 1
    with (folder / "starts.tsv").open("w", encoding="ascii") as out:
        for words, n in totals.items():
            print(" ".join(words), n, concerns[words], sep="\t", file=out)
    with (folder / "frequencies.tsv").open("w", encoding="ascii") as out:
        for x, n in frequency.items():
            print(x, n, before[x], after[x], sep="\t", file=out)


def expand(statements: Data, table: Observations) -> Iterator[tuple[str, ...]]:
    """Record only A K Y T that the second pass of the writer would use."""
    permitted = {}
    for k in table.mobile:
        h = max((z for z in table.ends if k.startswith(z)), key=len, default="")
        if h:
            permitted[k] = h
    changes: dict[tuple[Words, Words], list[tuple[str, str, str, str]]] = defaultdict(
        list
    )
    for row, uid in statements:
        for i in range(1, min(len(row) - 2, PREFIX + 1)):
            k, y = row[i : i + 2]
            if k in permitted and y not in table.mobile:
                changes[(row[:i], row[i + 2 :])].append((k, permitted[k], y, uid))
    for row, left in statements:
        for i in range(1, min(len(row) - 1, PREFIX + 1)):
            x = row[i]
            if x in table.mobile:
                continue
            for k, h, y, right in changes.get((row[:i], row[i + 1 :]), ()):
                if x != y:
                    yield x, k, h, y, left, right


def train(method: str) -> None:
    """Apply the same counting procedures to one new division of the corpus."""
    folder = WORK / method
    folder.mkdir(exist_ok=True, parents=True)
    statements, questions = sample(Rule.load(method))
    print(method, len(statements), len(questions), flush=True)
    moves: Counter[str] = Counter()
    with (folder / "alignments.tsv").open("w", encoding="ascii") as out:
        total = 0
        for f, left, right in align(statements, questions):
            if f.after == f.first and not f.before:
                moves[f.first] += 1
            print(*f.columns(), left, right, sep="\t", file=out)
            total += 1
    print(method, "alignments", total, "swaps", moves.total(), flush=True)
    places(statements, {x for x, n in moves.items() if n >= MIN_MOVE}, folder)
    table = Observations(method, folder=folder)
    with (folder / "expanded.tsv").open("w", encoding="ascii") as out:
        for record in expand(statements, table):
            print(*record, sep="\t", file=out)
    # All punctuation other than End has gone, including internal apostrophes.
    (folder / "attached.tsv").write_text("", encoding="ascii")
    writer = Transfer(table, extra="again")
    print(
        method,
        "heads",
        sorted(table.mobile),
        "insert",
        table.add,
        "deletions",
        table.suffixes,
        "changes",
        len(writer.match),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("methods", nargs="+", choices=METHODS)
    for name in parser.parse_args().methods:
        train(name)
