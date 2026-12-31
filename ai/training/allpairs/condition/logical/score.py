"""Replay the blinded judgments on the frozen Brown questions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from random import Random
from typing import TYPE_CHECKING

from .prepare import HERE, METHODS, WORK, data, digest, packet, panels, write

if TYPE_CHECKING:
    from pathlib import Path

    from .prepare import Question

type Votes = dict[str, str]


def ballot(path: Path, n: int) -> str:
    """Reject shifted blocks and incomplete ballots."""
    blocks = path.read_text(encoding="utf-8").splitlines()
    if len(blocks) != (n + 9) // 10:
        raise ValueError(path)
    result = ""
    for i, row in enumerate(blocks):
        number, grades = row.split()
        if (
            number != f"{i + 1:03}"
            or len(grades) != min(10, n - 10 * i)
            or set(grades) - set("YGMU")
        ):
            raise ValueError((path, row))
        result += grades
    return result


def disputed(a: str, b: str) -> bool:
    """Both negative reasons count as a rejection."""
    return "U" in {a, b} or (a == "Y") != (b == "Y")


def read_panels(shown: Votes, *, collect: bool) -> tuple[Votes, Votes]:
    """Bind both sets of grades to the checksummed packet order."""
    path = HERE / "ratings.tsv"
    groups = panels(shown)
    if collect:
        write(
            path,
            "".join(
                f"{name}\t{ballot(WORK / 'votes' / name, len(keys))}\n"
                for name, keys in groups.items()
            ),
        )
    pair: dict[str, Votes] = {"A": {}, "B": {}}
    manifest = "reader\tlines\tsha256\n"
    for (name, keys), row in zip(
        groups.items(), path.read_text(encoding="utf-8").splitlines(), strict=True
    ):
        who, grades = row.split()
        if who != name or set(grades) - set("YGMU"):
            raise ValueError(name)
        manifest += f"{name}\t{len(keys)}\t{digest(packet(keys, shown))}\n"
        pair[name[0]].update(zip(keys, grades, strict=True))
    if manifest != (HERE / "packets.tsv").read_text(encoding="utf-8"):
        raise ValueError("Packet mismatch")
    return pair["A"], pair["B"]


def interval(cluster: list[tuple[int, int]]) -> tuple[float, float]:
    """Resample whole documents together for both rules."""
    rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    draws = []
    for _ in range(10000):
        sample = rng.choices(cluster, k=len(cluster))
        draws.append(100 * sum(d for d, _ in sample) / sum(n for _, n in sample))
    draws.sort()
    return round(draws[249], 3), round(draws[9749], 3)


def passed(k: str | None, votes: Votes) -> bool:
    """Accept an original even if a control was rejected."""
    return k is None or votes[k] == "Y"


def compare(questions: list[Question], votes: Votes, left: str, right: str) -> None:
    """Compare logical outcomes within each question and document."""
    i, j = METHODS.index(left), METHODS.index(right)
    counts: Counter[tuple[bool, bool]] = Counter()
    docs: dict[str, list[int]] = defaultdict(list)
    changed = 0
    for q in questions:
        a, b = q.answers[i], q.answers[j]
        x, y = passed(a, votes), passed(b, votes)
        counts[(x, y)] += 1
        docs[q.doc].append(x - y)
        changed += a != b
    cluster = [(sum(v), len(v)) for _, v in sorted(docs.items())]
    wins, losses = counts[(True, False)], counts[(False, True)]
    signs = Counter((d > 0) - (d < 0) for d, _ in cluster)
    print(
        left,
        right,
        len(questions),
        changed,
        wins,
        losses,
        counts[(True, True)],
        counts[(False, False)],
        wins - losses,
        signs[1],
        signs[-1],
        signs[0],
        interval(cluster),
    )


def report(questions: list[Question], votes: Votes, review: set[str]) -> None:
    """Report all methods and the two places where deeper decisions matter."""
    for i, name in enumerate(METHODS):
        labels = Counter(
            "exact" if (code := q.answers[i]) is None else votes[code]
            for q in questions
        )
        total = labels["exact"] + labels["Y"]
        print(
            name,
            labels["exact"],
            labels["Y"],
            total,
            round(100 * total / len(questions), 3),
            labels["U"],
        )
    print(
        "left right n changed wins losses both neither net docs+ docs- docs= interval(pp)"
    )
    for x, y in (
        ("full", "one"),
        ("full", "two"),
        ("two", "one"),
        ("one", "near"),
        ("full", "near"),
        ("revision", "one"),
        ("revision", "near"),
    ):
        compare(questions, votes, x, y)
    for change in ("new", "revision"):
        print(change)
        compare([q for q in questions if q.change == change], votes, "full", "one")
    weights: Counter[str] = Counter()
    base = 0
    for q in questions:
        for i, sign in ((3, 1), (1, -1)):
            k = q.answers[i]
            if k is not None and k in review:
                weights[k] += sign
            else:
                base += sign * passed(k, votes)
    print(
        "extreme net range",
        base + sum(min(0, v) for v in weights.values()),
        base + sum(max(0, v) for v in weights.values()),
    )


def outcomes(questions: list[Question], votes: Votes) -> str:
    """Expose the paired results in source order without recording the text."""
    lines: list[str] = ["\t".join(("document", "change", *METHODS))]
    for q in questions:
        row = [
            "E" if k is None else "N" if votes[k] in {"G", "M"} else votes[k]
            for k in q.answers
        ]
        lines.append("\t".join([q.doc, q.change, *row]))
    return "\n".join(lines) + "\n"


def main() -> None:
    """Collect reader files once, then replay the saved ballots by default."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--settle", action="store_true")
    args = parser.parse_args()
    questions, shown, controls = data()
    a, b = read_panels(shown, collect=args.collect)
    other = shown.keys() - controls
    ids = sorted(
        (k for k in other if disputed(a[k], b[k])), key=lambda k: digest("lead/" + k)
    )
    if args.collect:
        write(WORK / "lead", packet(ids, shown))
        print(len(ids))
        return
    path = HERE / "lead.tsv"
    if args.settle:
        write(
            path,
            "".join(
                f"{k}\t{grade}\n"
                for k, grade in zip(
                    ids, ballot(WORK / "decision", len(ids)), strict=True
                )
            ),
        )
    lead = dict(row.split() for row in path.read_text(encoding="utf-8").splitlines())
    if list(lead) != ids or set(lead.values()) - set("YGMU"):
        raise ValueError("Lead ballot mismatch")
    for panel in (a, b):
        print(
            "other",
            Counter(panel[k] for k in other),
            "control",
            Counter(panel[k] for k in controls),
        )
        print(
            "passes",
            [
                sum(passed(q.answers[i], panel) for q in questions)
                for i in range(len(METHODS))
            ],
        )
        compare(questions, panel, "full", "one")
    print(
        "binary disagreement",
        sum((a[k] == "Y") != (b[k] == "Y") for k in other),
        "review",
        len(ids),
        Counter(lead.values()),
    )
    final = a | lead
    results = outcomes(questions, final)
    output = HERE / "outcomes.tsv"
    if args.settle:
        write(output, results)
    if output.read_text(encoding="utf-8") != results:
        raise ValueError("Changed paired results")
    report(questions, final, set(ids))


if __name__ == "__main__":
    main()
