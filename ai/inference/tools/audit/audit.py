"""Audit held-out comparison labels or split a dataset by entity."""

from __future__ import annotations

import argparse
import csv
import json
from collections import deque
from contextlib import nullcontext
from dataclasses import asdict, dataclass
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable
    from typing import TextIO

FIELDS = ["anchor", "left", "right", "answer"]
ANSWERS = {"left", "right", "equal"}
type Pair = tuple[str, str]
type Report = dict[str, dict[str, int | float | None]]


@dataclass(frozen=True)
class Row:
    """A comparison with an optional predicted answer."""

    anchor: str
    left: str
    right: str
    answer: str
    prediction: str = ""

    def __post_init__(self) -> None:
        """Reject ragged or ambiguous labels and IDs."""
        entities = self.entities()
        if len(entities) != 3 or any(not x or x != x.strip() for x in entities):
            raise ValueError("expected three distinct, nonempty, trimmed entity IDs")
        if self.answer not in ANSWERS or (
            self.prediction and self.prediction not in ANSWERS
        ):
            raise ValueError("expected left, right or equal")

    def entities(self) -> set[str]:
        """Return all three entity IDs."""
        return {self.anchor, self.left, self.right}

    def pairs(self, *, local: bool) -> tuple[Pair, Pair]:
        """Keep the anchor first for directed comparisons."""

        def pair(other: str) -> Pair:
            if local or self.anchor < other:
                return self.anchor, other
            return other, self.anchor

        return pair(self.left), pair(self.right)


def read_csv(path: Path | str) -> list[Row]:
    """Read strict CSV with one answer per row."""
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = next(reader, list[str]())
        if header not in (FIELDS, [*FIELDS, "prediction"]):
            raise ValueError(f"{path}: expected anchor,left,right,answer[,prediction]")
        rows: list[Row] = []
        for number, values in enumerate(reader, 1):
            if len(values) != len(header):
                raise ValueError(f"{path}: wrong field count in record {number}")
            try:
                rows.append(Row(*values))
            except ValueError as exc:
                raise ValueError(f"{path}: record {number}: {exc}") from exc
        if not rows:
            raise ValueError(f"{path}: no comparisons")
        return rows


class Index:
    """Edges are observed inequalities, with ties traversable both ways."""

    def __init__(self, train: Iterable[Row], *, local: bool = False):
        """Build a sparse graph and reject inconsistent comparisons."""
        self.local = local
        self.edges: dict[Pair, dict[Pair, int]] = {}
        strict: list[tuple[Pair, Pair, int]] = []
        ties: dict[Pair, list[Pair]] = {}
        for i, row in enumerate(train, 1):
            x, y = row.pairs(local=local)
            if row.answer == "right":
                x, y = y, x
            self.edges.setdefault(x, {}).setdefault(y, i)
            self.edges.setdefault(y, {})
            if row.answer == "equal":
                self.edges[y].setdefault(x, i)
                ties.setdefault(x, []).append(y)
                ties.setdefault(y, []).append(x)
            else:
                strict.append((x, y, i))

        # Collapse equality components before checking for strict cycles.
        root: dict[Pair, Pair] = {}
        for x in self.edges:
            if x in root:
                continue
            stack = [x]
            while stack:
                node = stack.pop()
                if node not in root:
                    root[node] = x
                    stack.extend(ties.get(node, []))
        graph: TopologicalSorter[Pair] = TopologicalSorter()
        for x in self.edges:
            graph.add(root[x])
        for x, y, _ in strict:
            graph.add(root[y], root[x])
        try:
            positions = {x: i for i, x in enumerate(graph.static_order())}
        except CycleError as exc:
            start, end = exc.args[1][:2]
            x, y, i = next(
                (x, y, i) for x, y, i in strict if root[x] == start and root[y] == end
            )
            witness = [i, *self.path(y, x)]
            raise ValueError(f"inconsistent training records {witness}") from exc
        self.position = {x: positions[root[x]] for x in root}

    def path(self, start: Pair, end: Pair) -> list[int]:
        """Find a shortest chain of training records."""
        queue = deque([start])
        parent = {start: start}
        while queue:
            x = queue.popleft()
            for y in self.edges[x]:
                if y in parent:
                    continue
                parent[y] = x
                if y == end:
                    proof: list[int] = []
                    current = end
                    while current != start:
                        previous = parent[current]
                        proof.append(self.edges[previous][current])
                        current = previous
                    return proof[::-1]
                queue.append(y)
        return []

    def infer(self, row: Row) -> tuple[str | None, list[int]]:
        """Infer from training only, independent of the test label and prediction."""
        x, y = row.pairs(local=self.local)
        if x not in self.edges or y not in self.edges:
            return None, []
        a, b = self.position[x], self.position[y]
        proof = self.path(y, x) if a > b else self.path(x, y)
        if not proof:
            return None, []
        if a == b:
            return "equal", proof
        return ("left" if a < b else "right"), proof


@dataclass
class Score:
    """Accuracy on rows with a prediction, including denominators."""

    count: int = 0
    scored: int = 0
    correct: int = 0

    def record(self, row: Row) -> None:
        """Update this group with one row."""
        self.count += 1
        if row.prediction:
            self.scored += 1
            self.correct += int(row.prediction == row.answer)

    def report(self) -> dict[str, int | float | None]:
        """Use null for accuracy if no predictions are present."""
        return {
            **asdict(self),
            "accuracy": self.correct / self.scored if self.scored else None,
        }


def audit(
    train: Iterable[Row],
    test: Iterable[Row],
    *,
    local: bool = False,
    proofs: TextIO | None = None,
) -> Report:
    """Stratify held-out rows by whether training logically settles them."""
    index = Index(train, local=local)
    groups = {
        key: Score()
        for key in ("overall", "direct", "deducible", "contradictory", "unresolved")
    }
    for i, row in enumerate(test, 1):
        inferred, proof = index.infer(row)
        if inferred is None:
            category = "unresolved"
        elif inferred != row.answer:
            category = "contradictory"
        elif len(proof) == 1:
            category = "direct"
        else:
            category = "deducible"
        groups[category].record(row)
        groups["overall"].record(row)
        if proofs:
            print(
                json.dumps(
                    {
                        "test_record": i,
                        "category": category,
                        "inferred": inferred,
                        "train_records": proof,
                    }
                ),
                file=proofs,
            )
    return {key: score.report() for key, score in groups.items()}


def split(
    rows: Iterable[Row], holdout: set[str], *, disjoint: bool = False
) -> tuple[list[Row], list[Row], int]:
    """Withhold rows touching any selected ID. Optionally exclude mixed rows."""
    train: list[Row] = []
    test: list[Row] = []
    dropped = 0
    missing = holdout.copy()
    for row in rows:
        entities = row.entities()
        missing.difference_update(entities)
        if entities.isdisjoint(holdout):
            train.append(row)
        elif disjoint and not entities <= holdout:
            dropped += 1
        else:
            test.append(row)
    if missing:
        raise ValueError(f"unknown entity IDs {sorted(missing)}")
    if not train or not test:
        raise ValueError("split would give an empty training or test set")
    return train, test, dropped


def _write(path: Path, rows: list[Row]) -> None:
    with path.open("x", encoding="utf-8", newline="") as stream:
        fields = (
            [*FIELDS, "prediction"] if any(row.prediction for row in rows) else FIELDS
        )
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(asdict(row) for row in rows)


def _run(args: argparse.Namespace) -> None:
    if args.command == "split":
        left, right, dropped = split(
            read_csv(args.source), set(args.holdout), disjoint=args.disjoint
        )
        if (
            args.train.resolve() == args.test.resolve()
            or args.train.exists()
            or args.test.exists()
        ):
            raise ValueError("use two distinct new output paths")
        _write(args.train, left)
        _write(args.test, right)
        print(json.dumps({"train": len(left), "test": len(right), "dropped": dropped}))
    else:
        train, test = read_csv(args.train), read_csv(args.test)
        with (
            args.proofs.open("x", encoding="utf-8")
            if args.proofs
            else nullcontext() as stream
        ):
            summary = audit(train, test, local=args.local, proofs=stream)
        print(json.dumps(summary, indent=2))


def main() -> None:
    """Run a dataset audit or generate two CSV files."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser(
        "check", help="score test questions against training facts"
    )
    check.add_argument("train", type=Path)
    check.add_argument("test", type=Path)
    check.add_argument(
        "--proofs", type=Path, help="write per-test inferences to a new JSONL file"
    )
    check.add_argument(
        "--local",
        action="store_true",
        help="keep rankings with different anchors independent",
    )
    partition = commands.add_parser(
        "split", help="write cold-start train and test CSV files"
    )
    partition.add_argument("source", type=Path)
    partition.add_argument("train", type=Path)
    partition.add_argument("test", type=Path)
    partition.add_argument(
        "--holdout", action="append", required=True, help="entity ID, repeatable"
    )
    partition.add_argument(
        "--disjoint",
        action="store_true",
        help="drop rows mixing held-out and training IDs",
    )
    args = parser.parse_args()
    try:
        _run(args)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
