"""Vote on anonymous two-choice problems without the key or an open writer."""

from __future__ import annotations

import json
from math import prod
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts.masked import TASKS, problems
from ai.training.prose.prompts.observe import COLUMNS, MARGINS, matrices, record
from ai.training.prose.prompts.stream import digest

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.prompts.masked import Problem
    from ai.training.prose.prompts.observe import Cells, Matrix

OUT = TASKS / "predictions.tsv"
TOKEN_SEAL = TASKS / "ranking.json"


def sign(i: int) -> int:
    """Keep ties unresolved."""
    return int(i > 0) - int(i < 0)


class Measurements(NamedTuple):
    """Keep paired dimensions aligned to the first or second masked choice."""

    problem: Problem
    extension: Matrix
    positions: list[Matrix]

    def direct(self, j: int) -> dict[str, int]:
        """Use only one prompt and both candidates.

        For prompt j, its two entries start at 2*j on each row.
        The final two numbers of either *margin* are the grand totals
        for each answer across all training pages.
        """
        a, b = 2 * j, 2 * j + 1
        literal = tuple(self.extension[k] for k in ("width", "pages", "sites"))
        first = tuple(counts[a] for counts in literal)
        second = tuple(counts[b] for counts in literal)
        totals = self.positions[0]["tokens"]
        results = {
            "literal": int(first > second) - int(second > first),
            "frequency": sign(totals[2] - totals[3]),
            "occupied": 0,
            "raw": 0,
            "far": 0,
            "last_three": 0,
        }
        for d, rows in enumerate(self.positions, 1):
            coverage = rows["exact"]
            results["occupied"] += int(coverage[a] > 0) - int(coverage[b] > 0)
            results["raw"] += sign(coverage[a] - coverage[b])
            for name in COLUMNS:
                if name in {"matched", "equal"}:
                    continue
                _, _, u, v = rows["tokens" if name == "occurrences" else "pages"]
                row = rows[name]
                vote = sign(row[a] * v - row[b] * u)
                results[name] = results.get(name, 0) + vote
                if name == "exact":
                    results["far" if d >= 4 else "last_three"] += vote
        return {k: sign(n) for k, n in results.items()}

    def paired(self) -> dict[str, int]:
        """Compare the number of supporting pairs of observations at each edit."""
        cells = [self.positions[d - 1] for d in self.problem.changed()]
        results = {}
        for name in COLUMNS:
            table = [counts[name] for counts in cells]
            yes = [a * d for a, _, _, d in table]
            no = [b * c for _, b, c, _ in table]
            results[name] = sign(sum(sign(x - y) for x, y in zip(yes, no, strict=True)))
            if name in {
                "exact",
                "article",
                "ordered",
                "paragraph",
                "reverse",
                "occurrences",
                "shorter",
                "longer",
            }:
                results["all_" + name] = sign(prod(yes) - prod(no))
        seen = [row["exact"] for row in cells]
        results["occupied"] = sign(
            sum(
                int(a > 0) + int(d > 0) - int(b > 0) - int(c > 0) for a, b, c, d in seen
            )
        )
        results["cell_wins"] = sign(sum(cell_vote(x) for x in seen))
        results["mutual"] = sign(sum(mutual(x) for x in seen))
        return results


def cell_vote(row: Cells) -> int:
    """Compare the two directions with the same four observations."""
    a, b, c, d = row
    return sign(a - b) + sign(d - c) + sign(a - c) + sign(d - b)


def mutual(row: Cells) -> int:
    """Require both assignments to be preferred from both origins at once."""
    a, b, c, d = row
    return int(min(a, d) > max(b, c)) - int(min(b, c) > max(a, d))


class Ballot(NamedTuple):
    """For direct decisions, +1 prefers the first option to the second."""

    direct: dict[str, tuple[int, int]]
    paired: dict[str, int]

    def lines(self, code: str) -> Iterator[str]:
        """List separate single-prompt choices followed by the joint assignment."""
        for name, (a, b) in self.direct.items():
            yield f"{code}\tsingle\t{name}\t{a}\t{b}\t{sign(a - b)}\n"
        for name, r in self.paired.items():
            yield f"{code}\tjoint\t{name}\t-\t-\t{r}\n"


def choose(m: Measurements) -> Ballot:
    """Keep both prompt answers independent until testing the known pair."""
    a, b = m.direct(0), m.direct(1)
    return Ballot({k: (v, b[k]) for k, v in a.items()}, m.paired())


def inputs() -> Iterator[Measurements]:
    """Release no assignment key in this pass."""
    if json.loads((TASKS / "seal.json").read_text(encoding="utf-8")) != record(TASKS):
        raise ValueError("The measurements changed")
    rows = matrices(TASKS / "counts.tsv", COLUMNS + MARGINS)
    widths = matrices(TASKS / "literal.tsv", ("width", "sites", "pages"))
    index = 0
    for task, (label, stats) in zip(problems(), widths, strict=True):
        if label != task.code():
            raise ValueError("Misaligned extension ballots")
        cases = []
        for _ in task.left:
            case, entry = next(rows)
            if int(case) != index:
                raise ValueError("Misaligned columns")
            cases.append(entry)
            index += 1
        yield Measurements(task, stats, cases)
    if next(rows, None) is not None:
        raise ValueError("Extra columns")


def signature() -> dict[str, str]:
    """Tie the predictions to the measurement ledger."""
    return {"observed": digest(TASKS / "seal.json"), "predictions": digest(OUT)}


def run() -> None:
    """Seal all recognitions before consulting the assignment key."""
    with OUT.open("w", encoding="utf-8") as out:
        for item in inputs():
            out.writelines(choose(item).lines(item.problem.code()))
    TOKEN_SEAL.write_text(
        json.dumps(signature(), sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    print(digest(TOKEN_SEAL), "blind choices")


if __name__ == "__main__":
    run()
