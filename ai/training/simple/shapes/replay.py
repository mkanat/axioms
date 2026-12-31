"""Recount signed observations as explicit triples and replay sampled compiled decisions."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
from heapq import nsmallest
from typing import TYPE_CHECKING

from ai.training.simple.shapes.audit import direct as exhaustive
from ai.training.simple.shapes.derive import proposals
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.origins import RADIUS, Matrix
from ai.training.simple.shapes.rows import ARTICLES, SIMPLE, TASKS, WORK, bodies, pairs
from ai.training.simple.shapes.sheet import check
from ai.training.simple.shapes.write import ROLES, Writer, direct

if TYPE_CHECKING:
    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Words

type Cell = tuple[str, int, str]


def inspect_intro(text: Words, eligible: set[str], mark: str) -> set[Cell]:
    """Collect distinct witnessed triples without encoding any positions."""
    units = bodies(text, mark)
    observed: set[Cell] = set()
    for t, early in enumerate(units[:-1]):
        future = units[t + 1]
        n = len(early)
        if not (3 <= n <= 96 and 3 <= len(future) <= 96 and n + len(future) <= 128):
            continue
        w = future[0]
        if w not in eligible:
            continue
        observed.add(("", 0, w))
        observed.update((v, 0, w) for v in early)
        observed.update((v, i, w) for i, v in enumerate(early[:RADIUS], 1))
        observed.update((v, -j, w) for j, v in enumerate(early[: -RADIUS - 1 : -1], 1))
    return observed


def matrix(data: Material, *, additional: bool) -> None:
    """Compare each cell one by one, including its sign and independent page count."""
    table = Matrix(data, additional=additional)
    alphabet = table.vocabulary
    held = {r.page for r in data.rows}
    if additional:
        with (WORK / "moved.tsv").open(encoding="utf-8") as f:
            for line in f:
                page, _, _, _, ties, _ = line.split("\t", 5)
                if ties == "1":
                    held.add(int(page))
    recount: Counter[Cell] = Counter()
    alternatives = set(alphabet.openings)
    for page, a, b in pairs(SIMPLE, "train"):
        if page not in held:
            first = inspect_intro(a, alternatives, data.end)
            first.update(inspect_intro(b, alternatives, data.end))
            recount.update(first)
    confirm(table, recount)
    print(
        len(table.counts),
        "cell counts confirmed, excluding movement pages",
        additional,
        flush=True,
    )


def confirm(table: Matrix, recount: Counter[Cell]) -> None:
    """Decode the positional table and verify the complete set of triples."""
    alphabet = table.vocabulary
    if len(recount) != len(table.counts):
        raise ValueError("Unexpected number of distinct cells")
    words = list(alphabet.words)
    for encoded, count in table.counts.items():
        row, col = divmod(encoded, len(alphabet.openings))
        if encoded >= alphabet.prior:
            word, offset = "", 0
        else:
            i, j = divmod(row, RADIUS * 2 + 1)
            word, offset = words[i], j - RADIUS
        cell = (word, offset, alphabet.openings[col])
        if recount.pop(cell) != count:
            raise ValueError(f"Count disagreement in {cell}")
    if recount:
        raise ValueError("Unexpected positions")


def replay(part: str, data: Material, limit: int) -> None:
    """Compare decisions on a fixed sample of sources with no access to references."""
    tasks = TASKS[:2] if part == "prompts" else TASKS
    folder = WORK / part
    check(folder / "outputs.sha256", [folder / f"{t}.answers.tsv" for t in tasks])
    for split in (True, False):
        writer = Writer(data, WORK, split=split)
        witnesses = tuple(direct(data, split=split))
        for task in tasks:
            if task.startswith("split") != split:
                continue

            def order(key: str, condition: str = task) -> bytes:
                return hashlib.sha256(
                    f"recount {part} {condition} {key}".encode()
                ).digest()

            cases = nsmallest(
                limit, proposals(part, task, data.end), key=lambda r: order(r[0].key)
            )
            for query, submitted in cases:
                received = writer.write(query.text)
                if submitted != received:
                    raise ValueError(f"Disagreement at {part}/{task}/{query.key}")
                if exhaustive(query.text, witnesses) != received["joint"]:
                    raise ValueError(
                        f"Incorrect full scan at {part}/{task}/{query.key}"
                    )
            print(
                part,
                task,
                len(cases),
                "full scans,",
                len(cases) * len(ROLES),
                "decisions",
                flush=True,
            )
        del writer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="*", choices=(*ARTICLES, "prompts"))
    parser.add_argument("--matrix", action="store_true")
    parser.add_argument("--cases", type=int, default=3)
    args = parser.parse_args()
    observations = load()
    if args.matrix:
        for extra in (False, True):
            matrix(observations, additional=extra)
    for cohort in args.part:
        replay(cohort, observations, args.cases)
