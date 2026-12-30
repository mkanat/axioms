"""Generate the pinned CSV workloads and independent exact Entity answers."""

from __future__ import annotations

import csv
import io
import sys
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.cases import implications, words
from ai.inference.experiments.algorithms.chains import Search

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Row

type Triple = tuple[int, int, int]
type Question = tuple[str, str, str, int]
HEADER = "subject,first,second,similarity\n"
BLOCKS = 4096
COPIES = 164
COUNT = 2000  # per category
A, B, C = 256, 257, 258


def _queries(
    graph: Search, names: list[str], sample: list[Triple], rng: Random
) -> list[Question]:
    rng.shuffle(sample)
    result: list[Question] = []
    for p, x, y in sample:
        a, b = (x, y) if rng.randrange(2) else (y, x)
        mask = sum(1 << (v + 1) for v in graph.answer(p, a, b))
        result.append((names[p], names[a], names[b], mask))
    return result


def _write(path: Path, questions: list[Question], rng: Random, copies: int = 1) -> None:
    with path.open("w", encoding="utf-8") as file:
        for p, a, b, mask in questions:
            prefix = f"{rng.randrange(copies)}:" if copies > 1 else ""
            file.write(f"{prefix}{p}\t{prefix}{a}\t{prefix}{b}\t{mask}\n")


def _copy_words(source: Path, output: Path) -> list[str]:
    labels: dict[str, None] = {}
    data = io.StringIO()
    writer = csv.writer(data, lineterminator="\n")
    with source.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        next(reader)
        for p, x, y, choice in reader:
            for label in (p, x, y):
                labels[label.removesuffix("[1]")] = None
            writer.writerow(("@" + p, "@" + x, "@" + y, choice))
    names = list(labels)
    if len(names) != 6119 or any(set("@\t\r\n").intersection(v) for v in names):
        raise ValueError("Unexpected word vocabulary")
    (output / "words.csv").write_bytes(source.read_bytes())
    template = data.getvalue().encode()
    with (output / "copies.csv").open("wb") as copies:
        copies.write(HEADER.encode())
        for i in range(COPIES):
            copies.write(template.replace(b"@", f"{i}:".encode()))

    return names


def _word_inputs(source: Path, output: Path, rng: Random) -> None:
    rows = words(source)  # Check digest and recover integer IDs in CSV order.
    names = _copy_words(source, output)
    graph = Search(rows)
    sample: list[Triple] = []
    for pool in (rows, implications(rows)):
        for tie in (False, True):
            choices = [(p, a, b) for p, a, b, v in pool if (v == 0) == tie]
            sample.extend(rng.sample(choices, COUNT))

    neighbors: defaultdict[int, set[int]] = defaultdict(set)
    for p, a, b, _ in rows:
        neighbors[p].update((a, b))
        neighbors[a].add(p)
        neighbors[b].add(p)
    subjects = [p for p in sorted(neighbors) if len(neighbors[p]) > 1]
    for _ in range(COUNT):
        while True:
            p = rng.choice(subjects)
            a, b = rng.sample(sorted(neighbors[p]), 2)
            if len(graph.answer(p, a, b)) == 3:
                sample.append((p, a, b))
                break
        p = rng.choice(subjects)
        a = rng.choice(sorted(neighbors[p]))
        b = rng.randrange(len(names))
        while b == p or b in neighbors[p]:
            b = rng.randrange(len(names))
        sample.append((p, a, b))
    questions = _queries(graph, names, sample, rng)
    _write(output / "words.tsv", questions, rng)
    _write(output / "copies.tsv", questions, rng, COPIES)


def _block() -> list[Row]:
    """Two rectangular grids followed by one chain, with shared leaves at the joins."""
    rows: list[Row] = []
    for hub, shift in ((A, 0), (B, 223)):
        leaves = [(i + shift) % 256 for i in range(256)]
        for i in range(224):
            if i % 16 < 15:
                rows.append((hub, leaves[i], leaves[i + 1], -1))
            if i < 208:
                rows.append((hub, leaves[i], leaves[i + 16], -1))
            if i < 32:
                rows.append((hub, leaves[i], leaves[i + 224], 0))
    chain = [(i + 190) % 256 for i in range(256)]
    rows.extend((C, i, j, -1) for i, j in pairwise(chain))
    rows.extend([(223, A, B, -1), (190, B, C, -1)])
    return rows


def _connected(output: Path, rng: Random) -> None:
    rows = _block()
    rng.shuffle(rows)
    names = [f"leaf{i}" for i in range(256)] + ["a", "b", "c"]
    template = "".join(
        f"@{names[p]},@{names[a]},@{names[b]},{'FIRST' if v else 'EQUAL'}\n"
        for p, a, b, v in rows
    ).encode()
    with (output / "connected.csv").open("wb") as file:
        file.write(HEADER.encode())
        for i in range(BLOCKS):
            file.write(template.replace(b"@", f"{i}:".encode()))
            if i + 1 < BLOCKS:
                # Insert the C-to-A distance between successive blocks.
                # Every 16th connector is a sink to bound directed path length.
                file.write(f"{i}:c,{i}:leaf189,{i + 1}:a,FIRST\n".encode())
                side = "SECOND" if (i + 1) % 16 == 0 else "FIRST"
                file.write(f"{i + 1}:a,{i}:c,{i + 1}:leaf0,{side}\n".encode())

    # A path that leaves a block can never re-enter it. None of the sampled
    # pairs are connectors, so one block suffices as an independent oracle.
    sample: list[Triple] = []
    for _ in range(COUNT):
        alias = rng.randrange(32)
        col, row = rng.randrange(15), rng.randrange(13)
        sample.extend(
            [
                (A, alias, alias + 224),  # tie
                (A, 16 * row + col + 1, 16 * (row + 1) + col),  # incomparable
                (B, rng.randrange(256), C),  # unseen distance
                (rng.randrange(256), A, C),  # crosses both joins
                (C, (190 + rng.randrange(64)) % 256, rng.randrange(126, 190)),
                (A, rng.randrange(16), 208 + rng.randrange(16)),
            ]
        )
    questions = _queries(Search(rows), names, sample, rng)
    _write(output / "connected.tsv", questions, rng, BLOCKS)


def generate(source: Path, output: Path) -> None:
    """Write three decision files and the corresponding labeled query streams."""
    if output.resolve() == source.resolve().parent:
        raise ValueError("Use a separate output directory")
    output.mkdir(parents=True, exist_ok=True)
    rng = Random(872014)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Reproducible sampling.
    _word_inputs(source, output, rng)
    _connected(output, rng)


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
