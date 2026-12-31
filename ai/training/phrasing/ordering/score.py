"""Score the saved continuations and the separate two-name diagnostic."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from itertools import batched
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from ai.training.completion.index import ROOT, Index
from ai.training.definitions.run import name
from ai.training.names.run import HERE as NAMES
from ai.training.phrasing.ordering.run import HERE, METHODS, OUT, panel
from ai.training.phrasing.ordering.search import punctuated
from ai.training.phrasing.score import Question, Trial, norm, questions, saved, tally
from ai.training.subjects.case import read

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.phrasing.ordering.rank import Rank
    from ai.training.phrasing.score import Row


def references(which: str) -> Iterator[Question]:
    """Use the answer key only after prediction."""
    if which == "dev":
        yield from (q for q in questions("test") if q.group == "governors")
        return
    keys = (HERE / "answers.tsv").read_text(encoding="utf-8").splitlines()
    for key, block in zip(keys, batched(panel(which), 4), strict=True):
        focus, a, b, left, right = key.split("\t")
        if (
            norm(a) == norm(b)
            or len(block) != 4
            or urlsplit(left).hostname == urlsplit(right).hostname
        ):
            raise ValueError("Invalid references")
        for i, prompt in enumerate(block):
            if norm(focus) not in norm(prompt):
                raise ValueError("Subject mismatch")
            wanted, other = (a, b) if i < 2 else (b, a)
            yield Question("heads", norm(focus), prompt, norm(wanted), norm(other))


def overlap(data: list[Trial]) -> None:
    """Report reuse of earlier subjects, answers and prompt starts."""
    subjects = {t.question.subject for t in data}
    answers = {t.question.expected for t in data}
    queries = {norm(t.question.prompt) for t in data}
    pairs = {(t.question.subject, t.question.expected) for t in data}
    print("unique", len(subjects), len(answers), len(queries), len(pairs))
    for earlier in ("dev", "test"):
        samples = list(questions(earlier))
        print(
            "overlap with",
            earlier,
            len(subjects & {q.subject for q in samples}),
            len(answers & {q.expected for q in samples}),
            len(queries & {norm(q.prompt) for q in samples}),
            len(pairs & {(q.subject, q.expected) for q in samples}),
        )
    atlas = (
        (NAMES.parent / "subjects" / "atlas.tsv")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    rows = [
        (f" {norm(w)} ", norm(a)) for line in atlas for w, a in [line.split("\t")[-2:]]
    ]
    print(
        "atlas subjects / pairs",
        sum(any(f" {s} " in text for text, _ in rows) for s in subjects),
        sum(
            any(f" {s} " in text and answer == a for text, answer in rows)
            for s, a in pairs
        ),
    )


def read_trials(path: Path, which: str) -> list[Trial]:
    """Check that each prediction was made on the exact visible prefix."""
    result = []
    for i, (q, row) in enumerate(zip(references(which), saved(path), strict=True)):
        if int(row["i"]) != i or row["prompt"] != q.prompt:
            raise ValueError("Different inputs")
        result.append(Trial(q, row))
    return result


def rank(row: Row, method: str) -> Rank:
    """Decode ranks, using an empty tuple when there is no witness."""
    return tuple(map(int, row[method].split()))


def forced(data: list[Trial], path: Path) -> None:
    """Compare the two ranks only where both titles occurred among candidates."""
    selected: dict[int, dict[str, Row]] = defaultdict(dict)
    with path.open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            i = int(row["i"])
            q = data[i].question
            if row["name"] in {q.expected, q.other}:
                selected[i][row["name"]] = row
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    reached = placed = 0
    for i, t in enumerate(data):
        q = t.question
        rows = selected[i]
        reached += q.expected in rows
        placed += bool(rows.get(q.expected, {}).get("ordered"))
        if len(rows) == 2:
            for method in METHODS:
                a = rank(rows[q.expected], method)
                b = rank(rows[q.other], method)
                counts[method][
                    "correct" if a > b else "crossed" if b > a else "tied"
                ] += 1
    print("reached / directly placed", reached, placed)
    for method, count in counts.items():
        print("two names", method, dict(count))


def corpus_audit(data: list[Trial], folder: Path) -> None:
    """Count exact eligible title spellings and any verbatim completions."""
    t = Index(folder / "index")
    case = read(folder, len(t.words))
    titles = folder / "train.titles"
    targets = {x.question.expected for x in data}
    available = set(punctuated(titles).values()) & targets
    with titles.open(encoding="utf-8") as stream:
        for line in stream:
            if (label := name(line.rstrip("\n"))) in targets:
                available.add(label)
    eligible = {
        a
        for a in available
        if any(code > 0 and case[code] > 0 for code in t.encode(a.split()))
    }
    print(
        "available / eligible / exact prompt plus reference / exact prompt plus prediction",
        sum(x.question.expected in available for x in data),
        sum(x.question.expected in eligible for x in data),
        sum(
            t.contains(
                t.encode((norm(x.question.prompt) + " " + x.question.expected).split())
            )
            for x in data
        ),
        sum(
            bool(x.first("ordered"))
            and t.contains(
                t.encode((norm(x.question.prompt) + " " + x.first("ordered")).split())
            )
            for x in data
        ),
    )
    print(
        "both titles eligible",
        sum(
            all(t.question.expected in eligible for t in block)
            for block in batched(data, 4)
        ),
    )


def report(source: str, which: str) -> None:
    """Compare methods on blocks of four continuations."""
    path = OUT / f"{source}-{which}.tsv"
    data = read_trials(path, which)
    if which == "test":
        overlap(data)
    fields = list(tally(data, "ordered"))
    print("method", *fields)
    for method in ("joint", *METHODS):
        counts = tally(data, method)
        print(method, *(counts[key] for key in fields))
    for i in range(4):
        rows = data[i::4]
        print(
            "position",
            i + 1,
            sum(t.hit("ordered") for t in rows),
            Counter((t.row["cue"], t.row["first"], t.row["second"]) for t in rows),
        )
    print(
        "subjects",
        sum(t.row["subject"] == t.question.subject for t in data),
        "excluding",
        sum(int(t.row["removed"] or 0) > 0 for t in data),
    )
    forced(data, path.with_suffix(".rows"))
    corpus_audit(data, ROOT / source)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", choices=["dev", "test"], default="test")
    parser.add_argument(
        "--source", choices=["structured", "encyclopedia"], default="structured"
    )
    args = parser.parse_args()
    report(args.source, args.panel)
