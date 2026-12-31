"""Prepare one continuation per article per reader, then score independent replies."""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.admit import ready
from ai.training.parallel.articles.answers import Screening
from ai.training.parallel.articles.forecast import folded
from ai.training.parallel.articles.origins import END, OUT
from ai.training.parallel.articles.propose import horizon

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.origins import Prompt

N = 64
READERS = 8
METHODS = ("single", "agreement", "whole12", "author")
FOLDER = OUT / "blind"


def shuffler(seed: str) -> random.Random:
    """Make selection and assignment reproducible on the same interpreter."""
    return random.Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Reproducible experiment.


def rich(start: Row) -> bool:
    """Use only visible positions to select openings with more lowercase words."""
    return (
        2 * sum(w.isalpha() for w in start) >= len(start)
        and sum(w.isalpha() and w.islower() for w in start) >= 5
    )


def display(words: Row) -> str:
    """Hide case differences between lookup methods and supplied examples."""
    return " ".join(folded(words))


class Item(NamedTuple):
    """One disagreement between two within-article methods."""

    q: Prompt
    options: dict[str, str]

    def previous(self) -> str:
        """Supply the same earlier source, ending after at most 12 more positions."""
        stop = (END,) if len(self.q.tail) <= 12 else ("…",)
        return display((*self.q.old, *self.q.tail[:12], *stop))


def sample(split: str) -> list[Item]:
    """Randomize within the fixed set before retaining one item per article."""
    corpus = Articles(split)
    blocked = Screening.read(split).overlap
    pool = []
    for trial, answers in ready(split):
        q = trial.prompt
        if (
            q.row in blocked
            or any(i in blocked for i in trial.panel.sources)
            or not rich(q.start)
            or not answers["whole12"]
            or folded(answers["single"]) == folded(answers["agreement"])
        ):
            continue
        pool.append((q, {k: display(answers[k]) for k in METHODS[:-1]}))
    shuffler("parallel articles " + split).shuffle(pool)
    choices: dict[str, Item] = {}
    for q, options in pool:
        if q.page in choices:
            continue
        page = corpus.by_row(q.row)
        row = tuple(corpus.paragraphs(page)[q.row - page.first].split())
        if row[: len(q.start)] != q.start:
            raise ValueError("Mismatched visible prefix")
        options["author"] = display(horizon(row[len(q.start) :]))
        choices[q.page] = Item(q, options)
        if len(choices) >= N:
            break
    return list(choices.values())


def lines(
    items: list[Item], split: str
) -> Iterator[tuple[int, list[str], tuple[str, ...]]]:
    """Assign each distinct completion to two readers seeing no other alternative."""
    order = shuffler("independent readers " + split)
    tickets = order.sample(range(100000, 999999), len(items) * READERS)
    for item in items:
        assigned = order.sample(range(READERS), READERS)
        for option in dict.fromkeys(item.options.values()):
            methods = tuple(k for k in METHODS if item.options[k] == option)
            for _ in range(2):
                key = str(tickets.pop())
                fields = [key, item.previous(), display(item.q.start), option]
                yield assigned.pop(), fields, methods


def write(split: str) -> None:
    """Save answer-free packets apart from the correspondence table."""
    folder = FOLDER / split
    folder.mkdir(parents=True, exist_ok=True)
    records = sample(split)
    packets: list[list[list[str]]] = [[] for _ in range(READERS)]
    mapping = {}
    for reader, row, methods in lines(records, split):
        packets[reader].append(row)
        mapping[row[0]] = reader, methods
    for j, packet in enumerate(packets):
        shuffler(f"reader {j} {split}").shuffle(packet)
        with (folder / f"p{j}.jsonl").open("w", encoding="utf-8") as f:
            for row in packet:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(split, len(records), "pages", [len(p) for p in packets])
    (folder / "map").write_text(json.dumps(mapping), encoding="utf-8")


def parse(path: Path) -> dict[str, tuple[int, int]]:
    """Check that each assigned record has one valid rating."""
    answers = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            key, flow, conflict = line.split()
            if (
                key in answers
                or flow not in {"0", "1", "2"}
                or conflict not in {"0", "1"}
            ):
                raise ValueError(f"Bad reply for {key}")
            answers[key] = int(flow), int(conflict)
    return answers


type Reply = dict[str, tuple[int, int]]
type Ticket = tuple[int, list[str], tuple[str, ...]]


def ratings(split: str, records: list[Item]) -> tuple[list[Reply], Iterator[Ticket]]:
    """Verify all tickets against the deterministic assignment."""
    folder = FOLDER / split
    reports = [parse(folder / f"r{j}.tsv") for j in range(READERS)]
    trials = list(lines(records, split))
    for j, report in enumerate(reports):
        if set(report) != {row[0] for reader, row, _ in trials if reader == j}:
            raise ValueError(f"Incorrect reply set for reader {j}")
    return reports, iter(trials)


def score(split: str) -> None:
    """Measure absolute ratings and paired differences without tuning the methods."""
    records = sample(split)
    reports, stream = ratings(split, records)
    scores: Counter[tuple[str, int | str]] = Counter()
    matches = Counter()
    pairs = Counter()
    agree = 0
    total = 0
    for item in records:
        sums = {}
        for _ in dict.fromkeys(item.options.values()):
            values = []
            for _rep in range(2):
                j, row, methods = next(stream)
                flow, conflict = reports[j][row[0]]
                values.append(flow)
                for k in methods:
                    scores[(k, flow)] += 1
                    scores[(k, "conflict")] += conflict
            total += 1
            agree += values[0] == values[1]
            for name in methods:
                sums[name] = sum(values)
        for x, y in combinations(METHODS, 2):
            pairs[(x, y, (sums[x] > sums[y]) - (sums[x] < sums[y]))] += 1
            matches[(x, y)] += item.options[x] == item.options[y]
    print("pages", len(records), "equal ratings", agree, "of", total)
    for k in METHODS:
        print(k, *(scores[(k, i)] for i in (0, 1, 2, "conflict")))
    for x, y in combinations(METHODS, 2):
        print(x, y, *(pairs[(x, y, i)] for i in (1, 0, -1)), matches[(x, y)])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    cli.add_argument("--score", action="store_true")
    args = cli.parse_args()
    if args.score:
        score(args.split)
    else:
        write(args.split)
