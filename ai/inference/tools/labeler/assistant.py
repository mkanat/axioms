"""Collect only unresolved judgments needed for complete rankings.

Run from the repository root with python3 -m ai.inference.tools.labeler.assistant.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from itertools import pairwise
from math import sqrt
from pathlib import Path

from ai.inference.heuristic.examples.similarity import Closure

type Question = tuple[str, str, str]
VALUES = {"left": -1, "equal": 0, "right": 1}
ANSWERS = {value: name for name, value in VALUES.items()}
HEADER = ("anchor", "left", "right", "answer")


class Assistant:
    """Track one ranking or all rankings under symmetric similarity."""

    def __init__(self, entities: list[str], *, anchor: str | None = None):
        """Use a separate anchor for ordinary rankings, otherwise ask about all."""
        labels = [*entities, anchor] if anchor is not None else entities
        if len(set(labels)) != len(labels) or any(not s.strip() for s in labels):
            raise ValueError("IDs must be distinct and nonblank, including anchor")
        if len(labels) < 3:
            raise ValueError("Need at least three IDs including the anchor")
        self._rows: dict[str, dict[str, int]] = {}
        index: dict[tuple[str, str], int] = {}
        for a in entities if anchor is None else [anchor]:
            row: dict[str, int] = {}
            for b in entities:
                if b != a:
                    edge = (a, b) if a < b else (b, a)
                    row[b] = index.setdefault(edge, len(index))
            self._rows[a] = row
        self._closure: Closure = Closure(len(index))

    def _indices(self, anchor: str, left: str, right: str) -> tuple[int, int]:
        if left == right:
            raise ValueError("Candidates must be distinct")
        try:
            row = self._rows[anchor]
            return row[left], row[right]
        except KeyError as exc:
            raise ValueError(f"Invalid question {(anchor, left, right)!r}") from exc

    def infer(self, anchor: str, left: str, right: str) -> str | None:
        """Return left, right, equal or None if the answer remains open."""
        answer = self._closure.answer(*self._indices(anchor, left, right))
        return None if answer is None else ANSWERS[answer]

    def add(self, anchor: str, left: str, right: str, answer: str) -> None:
        """Record a judgment. Reject contradictions without changing state."""
        if answer not in VALUES:
            raise ValueError("Answer must be left, right or equal")
        i, j = self._indices(anchor, left, right)
        known = self._closure.answer(i, j)
        if known is None:
            self._closure.record(i, j, VALUES[answer])
        elif known != VALUES[answer]:
            raise ValueError(
                f"Contradiction at {(anchor, left, right)!r}: "
                f"expected {ANSWERS[known]}, received {answer}"
            )

    def next_question(self) -> Question | None:
        """Choose neighbors with the smallest gap in normalized Closest Rank."""
        graph = self._closure
        counts = [
            x.bit_count() + y.bit_count()
            for x, y in zip(graph.successors, graph.predecessors, strict=True)
        ]
        scores = [graph.score(i) / sqrt(count) for i, count in enumerate(counts)]
        best = (float("inf"), 0)
        choice = None
        for anchor, row in self._rows.items():
            ordered = sorted(row, key=lambda name: scores[row[name]], reverse=True)
            for left, right in pairwise(ordered):
                i, j = row[left], row[right]
                gap = (scores[i] - scores[j], counts[i] + counts[j])
                if gap < best and graph.answer(i, j) is None:
                    choice = (anchor, left, right)
                    if gap == (0, 4):
                        return choice
                    best = gap
        return choice

    def rankings(self) -> dict[str, list[list[str]]]:
        """Export ordered tie groups. Never silently guess unresolved ranks."""
        result: dict[str, list[list[str]]] = {}
        for anchor, row in self._rows.items():
            groups: list[list[str]] = []
            for item in sorted(
                row, key=lambda name: self._closure.score(row[name]), reverse=True
            ):
                answer = self.infer(anchor, groups[-1][0], item) if groups else "left"
                if answer is None:
                    raise ValueError("Rankings still incomplete")
                if answer == "equal":
                    groups[-1].append(item)
                else:
                    groups.append([item])
            result[anchor] = groups
        return result


def load(session: Assistant, path: Path) -> None:
    """Replay existing judgments in file order, identifying bad rows."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        if next(rows, []) != list(HEADER):
            raise ValueError(f"Expected header {','.join(HEADER)}")
        for row in rows:
            try:
                anchor, left, right, answer = row
                session.add(anchor, left, right, answer)
            except ValueError as exc:
                raise ValueError(f"{path}:{rows.line_num}: {exc}") from exc


def _save(path: Path, question: Question, answer: str) -> None:
    # An imported CSV might not end with a newline.
    with path.open("a+b") as file:
        size = file.tell()
        if size:
            file.seek(-1, 2)
            if file.read(1) not in {b"\n", b"\r"}:
                file.write(b"\n")
    with path.open("a", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        if not size:
            writer.writerow(HEADER)
        writer.writerow((*question, answer))


def run(session: Assistant, path: Path, *, preview: bool) -> None:
    """Collect judgments until complete, paused or previewing."""
    if path.exists() and path.stat().st_size:
        load(session, path)
    aliases = {"l": "left", "r": "right", "e": "equal"}
    while (question := session.next_question()) is not None:
        if preview:
            print(
                json.dumps({"question": dict(zip(HEADER[:3], question, strict=True))})
            )
            return
        anchor, left, right = question
        print(
            f"{anchor!r}: prefer [l] {left!r}, [r] {right!r}, [e] equal, [q] save and quit?",
            file=sys.stderr,
        )
        raw = sys.stdin.readline()
        if not raw or raw.strip().lower() in {"q", "quit"}:
            return
        key = raw.strip().lower()
        answer = aliases.get(key, key)
        if answer not in VALUES:
            print("Please enter l, r, e or q.", file=sys.stderr)
            continue
        session.add(*question, answer)
        _save(path, question, answer)
    print(json.dumps({"rankings": session.rankings()}, indent=2))


def main() -> None:
    """Read one item ID per line and resume or create the comparison CSV."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", type=Path, help="one candidate ID per line")
    parser.add_argument("labels", type=Path, help="CSV of direct observations")
    parser.add_argument("--anchor", help="rank all items for this single criterion")
    parser.add_argument(
        "--next", action="store_true", help="preview next question only"
    )
    args = parser.parse_args()
    try:
        items = args.items.read_text(encoding="utf-8-sig").splitlines()
        session = Assistant(items, anchor=args.anchor)
        run(session, args.labels, preview=args.next)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
