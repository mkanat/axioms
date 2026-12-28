"""Check the fixed Collection hypothesis using only a grid of model choices."""

from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.inference.experiments.compression.tokens.basis import Fact, reduce_facts

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

type Grid = list[list[int]]
type Scores = list[list[float]]
type Rectangle = tuple[int, int, int, int]


def signs(scores: Scores) -> Grid:
    """Give the inference procedure only the winner, abstaining on ties."""
    if (
        len(scores) < 2
        or len(scores[0]) < 2
        or any(len(s) != len(scores[0]) for s in scores)
    ):
        raise ValueError("Expected at least two words and two contexts")
    return [[(x > 0) - (x < 0) for x in row] for row in scores]


def crossings(grid: Grid) -> list[Rectangle]:
    """Find all strict reversals by comparing sets of winning contexts."""
    conflicts = []
    for u, v in combinations(range(len(grid[0])), 2):
        up = [i for i, row in enumerate(grid) if row[u] > 0 > row[v]]
        down = [j for j, row in enumerate(grid) if row[v] > 0 > row[u]]
        conflicts.extend((i, j, u, v) for i in up for j in down)
    return conflicts


def minimum(grid: Grid) -> int:
    """Compile a consistent sheet into scalar positions and count the necessary signs."""
    # Each comparison orders a word position and a context threshold. Number
    # these scalars as the incident edges of a star to reuse the proof engine.
    n, m = len(grid), len(grid[0])
    facts = []
    for i, row in enumerate(grid):
        for j, choice in enumerate(row, n):
            if not choice:
                raise ValueError("A tie in logits does not assert equality")
            facts.append(Fact(i, j) if choice > 0 else Fact(j, i))
    proof = reduce_facts(n + m + 1, facts)
    ranks = proof.ranks()
    for a, b, _ in facts:
        if proof.compare(a, b) != -1 or ranks[a] >= ranks[b]:
            raise AssertionError("The scalar model failed to recover a comparison")
    return len(proof.facts)


def survey(n: int, m: int, ask: Callable[[int, int], int]) -> Grid:
    """Discover the answers one row at a time under the strict midpoint hypothesis."""
    counts = [0] * m
    result = []
    for i in range(n):
        # More wins in completed rows proves a larger word position. Equal
        # counts leave the order open. Split the remaining levels in half.
        row = [0] * m
        while 0 in row:
            levels = sorted({k for k, x in zip(counts, row, strict=True) if not x})
            level = levels[len(levels) // 2]
            j = next(j for j in range(m) if not row[j] and counts[j] == level)
            sign = ask(i, j)
            if sign not in {-1, 1}:
                raise ValueError("A strict choice was required")
            row[j] = sign
            for h, k in enumerate(counts):
                if not row[h] and sign * (k - level) > 0:
                    row[h] = sign
        result.append(row)
        for j, x in enumerate(row):
            counts[j] += x > 0
    return result


def infer(grid: Grid, i: int, j: int) -> set[int]:
    """Try each three-answer proof without looking at the withheld cell (i,j)."""
    answers = set()
    for k, other in enumerate(grid):
        if k == i or not other[j]:
            continue
        for h, side in enumerate(other):
            if h != j and side == -other[j] and grid[i][h] == other[j]:
                answers.add(other[j])
    return answers


class Check(NamedTuple):
    """Count local predictions, agreement with the model and baseline wins."""

    answered: int
    matched: int
    both: int
    cue: int
    word: int


def check(grid: Grid) -> Check:
    """Withhold each decision in turn, abstaining on missing or conflicting proofs."""
    answered = matched = both = cue = word = 0
    for i, row in enumerate(grid):
        for j, choice in enumerate(row):
            if not choice:
                continue
            predicted = infer(grid, i, j)
            both += len(predicted) == 2
            if len(predicted) != 1:
                continue
            answered += 1
            matched += choice in predicted
            cue += choice * (sum(row) - choice) > 0
            word += choice * (sum(r[j] for r in grid) - choice) > 0
    return Check(answered, matched, both, cue, word)


def report(
    name: str, words: list[str], grid: Grid, scores: Scores | None = None
) -> None:
    """Print a contradiction if one exists and evaluate each local prediction."""
    conflicts = crossings(grid)
    ties = sum(row.count(0) for row in grid)
    count = minimum(grid) if not conflicts and not ties else None
    queried = set()

    def ask(i: int, j: int) -> int:
        queried.add((i, j))
        return grid[i][j]

    errors = None
    if not ties:
        predicted = survey(len(grid), len(words), ask)
        errors = sum(
            a != b
            for first, second in zip(grid, predicted, strict=True)
            for a, b in zip(first, second, strict=True)
        )
    print(
        name,
        len(grid) * len(words),
        ties,
        len(conflicts),
        count,
        len(queried),
        errors,
        *check(grid),
    )
    if conflicts and scores is not None:

        def margins(rect: Rectangle) -> tuple[float, ...]:
            i, j, u, v = rect
            return scores[i][u], scores[i][v], scores[j][u], scores[j][v]

        witness = max(conflicts, key=lambda x: min(map(abs, margins(x))))
        i, j, u, v = witness
        print(
            "  rows",
            i + 1,
            j + 1,
            "words",
            words[u],
            words[v],
            "gaps",
            *margins(witness),
        )


def recorded() -> Iterator[tuple[str, list[str], Grid]]:
    """Load only the measured signs for the two ten-context experiments."""
    path = Path(__file__).with_name("topics.json")
    data: dict[str, list[str]] = json.loads(path.read_text(encoding="utf-8"))
    if data["options"] != ["lender", "shore"]:
        raise ValueError("Expected the lender and shore prompts")
    for name, rows in data.items():
        if "-" in name:
            form = name.split("-")[-1]
            if len(data["prompts" + form]) != len(rows) or any(
                len(row) != len(data["words"]) for row in rows
            ):
                raise ValueError("Incomplete topic sheet")
            yield (
                name,
                data["words"],
                [["S?L".index(c) - 1 for c in row] for row in rows],
            )


def audit(
    gaps: Scores, observed: list[list[float | None]], supplied: Grid
) -> list[tuple[int, int]]:
    """Check an independent adaptive run, including which prompts it skipped."""
    grid = signs(gaps)
    calls = set()

    def ask(i: int, j: int) -> int:
        calls.add((i, j))
        return grid[i][j]

    if survey(len(grid), len(grid[0]), ask) != supplied:
        raise ValueError("The adaptive decisions did not replay")
    errors = []
    for i, (row, recorded_row) in enumerate(zip(gaps, observed, strict=True)):
        for j, (gap, read) in enumerate(zip(row, recorded_row, strict=True)):
            expected = gap if (i, j) in calls else None
            if read != expected:
                raise ValueError("The query schedule or a measured gap changed")
            if supplied[i][j] != grid[i][j]:
                errors.append((i, j))
    return errors


def main() -> None:
    """Read JSON lines from the checkpoint experiment."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--replay",
        action="store_true",
        help="Use the stored topic decisions without a model",
    )
    mode.add_argument(
        "--audit",
        type=Path,
        help="Compare a separate --survey file with the full run on stdin",
    )
    args = parser.parse_args()
    print("name cells ties crossings minimum asked errors", *Check._fields)
    if args.replay:
        for name, words, grid in recorded():
            report(name, words, grid)
        return
    runs = (
        iter(args.audit.read_text(encoding="utf-8").splitlines())
        if args.audit
        else None
    )
    for line in sys.stdin:
        data = json.loads(line)
        name, words, scores = data["name"], data["words"], data["gaps"]
        grid = signs(scores)
        if name.startswith("topics"):
            report(name + "-small", words[:3], [row[:3] for row in grid], scores)
        report(name, words, grid, scores)
        if runs is not None:
            adaptive = json.loads(next(runs, "{}"))
            if any(
                adaptive.get(k) != data[k]
                for k in ("name", "words", "options", "prompts")
            ):
                raise ValueError("Expected matching experiments in the same order")
            for i, j in audit(scores, adaptive["observed"], adaptive["choices"]):
                print(
                    "  missed",
                    data["prompts"][i].format(word=words[j]),
                    "gap",
                    scores[i][j],
                )
    if runs is not None and next(runs, None) is not None:
        raise ValueError("Unexpected extra adaptive results")


if __name__ == "__main__":
    main()
