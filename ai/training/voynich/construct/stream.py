"""Run the same signed-position grammar over every EVA unit of an entire line."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.continuation.matrix import Matrix as Continuation
from ai.training.voynich.grammar import pieces

from .data import END, PANELS, SOURCE, START, divide, lines, windows
from .matrix import Matrix
from .score import RESULTS, save

if TYPE_CHECKING:
    from .data import Line, Rows
    from .score import Values


def represent(row: Line, space: str) -> Line:
    """Represent a space with one dot or erase the boundary entirely."""
    return row if space == "word" else pieces(space.join(row))


def controls(row: Line, space: str) -> dict[str, Line]:
    """Preserve the sign inventory, changing word order or internal spelling."""
    results = {
        "text": represent(row, space),
        "reverse": represent(row[::-1], space),
        "interior": represent((row[0], *row[1:-1][::-1], row[-1]), space),
    }
    if space != "word":

        def reverse(word: str) -> str:
            signs = pieces(word)
            return (
                "".join((signs[0], *signs[1:-1][::-1], signs[-1]))
                if len(signs) > 3
                else word
            )

        results["spelling"] = represent(tuple(map(reverse, row)), space)
    return results


def score(training: Rows, held: Rows, space: str) -> list[Values]:
    """Compare the original order and each change at the same observed length."""
    train = [represent(r, space) for r in training]
    old = set(train)
    matrix = Matrix(train)
    local = {t for r in train for t in windows((START, *r, END), 3)}
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for row in held:
        views = controls(row, space)
        original = views["text"]
        literal = matrix.accepts(original)
        joint = literal and all(t in local for t in windows((START, *original, END), 3))
        for key, r in views.items():
            if key != "text" and r == original:
                continue
            all_pairs = matrix.accepts(r)
            adjacent = all_pairs and all(
                t in local for t in windows((START, *r, END), 3)
            )
            for method, x, y in (
                ("positions", literal, all_pairs),
                ("plus-triples", joint, adjacent),
            ):
                c = counts[(key, method)]
                c["n"] += 1
                c["copy"] += int(r in old)
                c["text"] += int(x)
                c["changed"] += int(y)
                c["only_text"] += int(x and not y)
                c["only_change"] += int(y and not x)
                c["both"] += int(x and y)
    return [
        (
            *k,
            *(
                v[f]
                for f in (
                    "n",
                    "copy",
                    "text",
                    "changed",
                    "only_text",
                    "only_change",
                    "both",
                )
            ),
        )
        for k, v in sorted(counts.items())
    ]


def continue_line(training: Rows, held: Rows, space: str) -> Values:
    """Supply five words' worth of signs. Ask for the exact remaining sequence."""
    matrix = Continuation(represent(r, space) for r in training)
    cases = answered = end = full = multi = 0
    for r in held:
        if len(r) <= 5:
            continue
        cases += 1
        prefix = represent(r[:5], space)
        truth = represent(r, space)[len(prefix) :]
        choices = matrix.choices(prefix)
        if not choices:
            continue
        answered += 1
        first = choices["repeated"][0]
        distance = matrix.distances(prefix, first)["origins"]
        output = matrix.bounded(prefix, first, distance)["pair"]
        end += int(not output)
        full += int(output == truth)
        multi += int(output == truth and len(r) > 6)
    return cases, answered, end, full, multi


def evaluate(job: tuple[Path, str]) -> tuple[list[Values], list[Values]]:
    """Use the identical held-out loci at each scale."""
    path, panel = job
    a, b = divide(path, panel)
    training = lines(a)
    held = [r.line for r in b if len(r.line) >= 3]
    result: list[Values] = []
    tails: list[Values] = []
    for name, space in (("words", "word"), ("signs", "."), ("unspaced", "")):
        result.extend((panel, name, *v) for v in score(training, held, space))
        tails.append((panel, name, *continue_line(training, held, space)))
    return result, tails


def main() -> None:
    """Audit full-line recognition and continuation by unit."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, [(args.source, p) for p in PANELS]))
    save(
        args.out / "stream.tsv",
        "panel unit control rule cases copies recorded other only_recorded only_other both",
        (r for a, _ in groups for r in a),
    )
    save(
        args.out / "stream-tail.tsv",
        "panel unit cases answered end exact multiple_words",
        (r for _, b in groups for r in b),
    )


if __name__ == "__main__":
    main()
