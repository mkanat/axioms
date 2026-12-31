"""Measure stopping, open completion and ambiguity at the very same first word."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.name_endings.forms import OUT, SOURCE
from ai.training.name_endings.run import LIMIT

if TYPE_CHECKING:
    from pathlib import Path


class Case(NamedTuple):
    """A prefix and its held-out continuation, joined only during scoring."""

    page: str
    kind: str
    prefix: tuple[str, ...]
    tail: tuple[str, ...]
    info: str
    choices: dict[str, tuple[str, ...]]

    @property
    def head(self) -> str:
        """The first Mass of the intended Collection."""
        return self.prefix[-1]


def read_results(path: Path, split: str, limit: int) -> list[Case]:
    """Keep blank responses, which mean stop immediately."""
    predictions = path / f"{split}-{limit}.tsv"
    print("Predictions", sha256(predictions.read_bytes()).hexdigest())
    result: list[Case] = []
    with (
        predictions.open(encoding="utf-8") as lines,
        (path / f"{split}.keys").open(encoding="utf-8") as key,
        (path / f"{split}.txt").open(encoding="utf-8") as text,
    ):
        header = next(lines).split()
        for pred, answer, original in zip(lines, key, text, strict=True):
            page, at, kind, title, info = answer.strip().split("\t")
            prefix = tuple(original.casefold().split())
            head, *tail = title.casefold().split()
            if head != prefix[-1] or int(at) != len(prefix) - 1:
                raise ValueError("Mismatched prompt")
            choices = {
                k: tuple(v.split())
                for k, v in zip(header, pred.rstrip("\n").split("\t"), strict=True)
            }
            result.append(Case(page, kind, prefix, tuple(tail), info, choices))
    return result


def measures(rows: list[Case], method: str) -> Counter[str]:
    """Disentangle the initial action, first new word, complete name and endpoint."""
    counts: Counter[str] = Counter()
    for row in rows:
        reference = row.tail
        answer = row.choices[method]
        exact = reference == answer
        counts["exact"] += exact
        counts["length"] += len(reference) == len(answer)
        counts["stop"] += not reference and exact
        if reference:
            counts["continue"] += bool(answer)
            counts["first"] += reference[:1] == answer[:1]
            counts["short"] += (
                0 < len(answer) < len(reference) and answer == reference[: len(answer)]
            )
            counts["long"] += (
                len(answer) > len(reference) and answer[: len(reference)] == reference
            )
            counts["whole"] += exact
    return counts


def summary(label: str, rows: list[Case]) -> None:
    """Record the true denominators independently of generated answers."""
    print(
        label,
        "queries",
        len(rows),
        "multi",
        sum(bool(r.tail) for r in rows),
        "heads",
        len({r.head for r in rows}),
        "titles",
        len({(r.head, r.tail) for r in rows}),
    )
    if not rows:
        return
    print("rule stop continue first length short long whole exact")
    for method in rows[0].choices:
        stats = measures(rows, method)
        print(
            method,
            *(
                stats[k]
                for k in (
                    "stop",
                    "continue",
                    "first",
                    "length",
                    "short",
                    "long",
                    "whole",
                    "exact",
                )
            ),
        )


def crossed(rows: list[Case], width: int, *, only_long: bool) -> None:
    """Compare the true match to all permutations preserving a terminal interval."""
    groups: dict[tuple[str, ...], list[Case]] = defaultdict(list)
    for row in rows:
        if row.tail or not only_long:
            groups[row.prefix[-width:]].append(row)
    eligible = [
        g
        for g in groups.values()
        if len({r.tail for r in g}) > 1 and (only_long or any(not r.tail for r in g))
    ]
    print("group", width, only_long, len(eligible), sum(map(len, eligible)))
    for method in rows[0].choices:
        correct = 0
        expected = balanced = 0.0
        for group in eligible:
            labels = Counter(r.tail for r in group)
            choices = Counter(r.choices[method] for r in group)
            correct += sum(r.tail == r.choices[method] for r in group)
            expected += sum(labels[k] * choices[k] for k in labels) / len(group)
            if not only_long:
                same = sum(
                    bool(r.tail) == bool(r.choices[method]) for r in group if r.tail
                )
                balanced += 0.5 * same / (len(group) - labels[()])
                same = sum(not r.choices[method] for r in group if not r.tail)
                balanced += 0.5 * same / labels[()]
        print(
            method,
            correct,
            round(expected, 2),
            round(100 * balanced / max(1, len(eligible)), 2),
        )


def overlap(rows: list[Case], index: Index, path: Path, method: str) -> None:
    """Measure which answers the text and the sampled continuations permit."""
    short: dict[int, set[tuple[int, ...]]] = defaultdict(set)
    with path.open(encoding="utf-8") as candidates:
        for line in candidates:
            head, tail, _ = line.rstrip("\n").split("\t")
            short[int(head)].add(tuple(map(int, tail.split())))
    checks: Counter[tuple[str, str]] = Counter()
    for row in rows:
        if not row.tail:
            continue
        sequence = index.encode(row.prefix)
        tail = index.encode(row.tail)
        offered = tuple(tail) in short[sequence[-1]]
        seen = index.contains(sequence[-1:] + tail)
        if offered and not seen:
            raise ValueError("Proposed a name never observed in training")
        flags = {
            "all": True,
            "observed": seen,
            "offered": offered,
            "left3": seen and index.contains(sequence[-4:] + tail),
            "left6": seen and index.contains(sequence[-7:] + tail),
            "exact": seen and index.contains(sequence + tail),
            "known": min(sequence[-1:] + tail) > 0,
            "held": row.info == "held",
            "mentioned": bool(set(row.tail).intersection(row.prefix[:-1])),
            "natural": seen and len(row.tail) > 1,
        }
        for key, yes in flags.items():
            if yes:
                checks[(key, "all")] += 1
                checks[(key, "hit")] += row.choices[method] == row.tail
                checks[(key, "modal")] += row.choices["modal"] == row.tail
    print("multi availability", method)
    for k in sorted({tag for tag, _ in checks}):
        print(k, checks[(k, "all")], checks[(k, "modal")], checks[(k, "hit")])


def main() -> None:
    """Evaluate ordinary names and the independent initials panel separately."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--method", default="joint")
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    trials = read_results(OUT, args.split, args.limit)
    for kind in ("mention", "letters"):
        rows = [r for r in trials if r.kind == kind]
        summary(kind, rows)
        if kind == "mention":
            summary("held", [r for r in rows if r.info == "held"])
            for width in (1, 2):
                crossed(rows, width, only_long=False)
                crossed(rows, width, only_long=True)
        if args.audit:
            overlap(
                rows,
                Index(SOURCE / "index"),
                OUT / f"{args.split}-{args.limit}.offers",
                args.method,
            )


if __name__ == "__main__":
    main()
