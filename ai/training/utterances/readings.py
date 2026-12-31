"""Select blinded utterances and check every display against its rating ID."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.prepare import number
from ai.training.utterances.measure import absent, cases
from ai.training.utterances.observe import OUT
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.measure import Row
    from ai.training.utterances.study import Trial

KEY = Path(__file__).with_name("ratings.tsv")
FOLDER = OUT / "review"
SIZE = 40
RULES = ("oneway", "copy", "close", "nearest", "reference", "displaced")
type Assignments = dict[str, dict[str, str]]


class Display(NamedTuple):
    """One method applied to one prefix with the answer hidden from selection."""

    group: str
    source: int
    method: str
    code: str
    text: str


def choose() -> dict[str, list[tuple[Trial, Row]]]:
    """Select two disjoint sets without testing any method against the answer."""
    book = Index(OUT / "normalized")
    result: dict[str, list[tuple[Trial, Row]]] = {"first": [], "novel": []}
    for q, row in cases(OUT, panel("test", 4), "test-4", earlier=True):
        if not row["copy"]:
            continue
        if len(result["first"]) < SIZE:
            result["first"].append((q, row))
        elif (
            row["oneway"] != row["copy"]
            and len(row["oneway"].split()) >= 4
            and absent(book, row["oneway"])
        ):
            result["novel"].append((q, row))
            if len(result["novel"]) == SIZE:
                return result
    raise ValueError("Missing review cases")


def displays() -> Iterator[Display]:
    """Vary the ending, retaining the full prompt and spacing for every rule."""
    for group, items in choose().items():
        for i, (q, row) in enumerate(items):
            row["displaced"] = items[(i + 1) % len(items)][1]["oneway"]
            row["reference"] = q.target
            for method in RULES:
                text = (q.prompt + " " + row[method]).rstrip()
                code = sha256(text.encode()).hexdigest()[:14]
                yield Display(group, q.uid, method, code, text)


def distribute(rows: Iterator[Display], slots: int) -> Assignments:
    """Give each reader at most one distinct ending per prompt."""
    items: dict[int, dict[str, str]] = {}
    for item in rows:
        choices = items.setdefault(item.source, {})
        if choices.setdefault(item.code, item.text) != item.text:
            raise ValueError("Hash collision")
    partitions: dict[str, dict[str, str]] = {}
    for run in "AB":
        for uid, choices in items.items():
            if len(choices) > slots:
                raise ValueError("Insufficient reader slots")
            readers = sorted(range(slots), key=lambda i: number(f"{run} {uid} {i}"))
            for i, (code, text) in zip(readers, sorted(choices.items()), strict=False):
                reader = f"{run}{i}"
                partitions.setdefault(reader, {})[code] = text
    return partitions


def prepare(assignments: Assignments, folder: Path) -> None:
    """Write one unlabeled, deterministically shuffled display file per reader."""
    folder.mkdir(exist_ok=True, parents=True)
    for label, displays_here in sorted(assignments.items()):
        content = "".join(
            f"{code}\t{text}\n" for code, text in sorted(displays_here.items())
        )
        (folder / f"{label}.tsv").write_text(content, encoding="utf-8")
        print(label, len(displays_here))


def read(folder: Path, label: str, wanted: dict[str, str]) -> dict[str, int]:
    """Require one valid judgment per assigned display."""
    path = folder / f"{label}-scores.tsv"
    scores: dict[str, int] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        code, value = line.split()
        if code in scores or value not in {"0", "1", "2"}:
            raise ValueError(f"Bad rating {label} {code}")
        scores[code] = int(value)
    if scores.keys() != wanted.keys():
        raise ValueError(f"Changed review set {label}")
    return scores


def merge(assignments: Assignments, folder: Path, key: Path) -> None:
    """Keep the judgments, leaving corpus text and assignments in scratch space."""
    votes: dict[str, dict[str, int]] = {"A": {}, "B": {}}
    for label, items in assignments.items():
        answers = read(folder, label, items)
        if set(votes[label[0]]).intersection(answers):
            raise ValueError("Repeated display")
        votes[label[0]].update(answers)
    if votes["A"].keys() != votes["B"].keys():
        raise ValueError("Missing second judgment")
    key.write_text(
        "".join(
            f"{code}\t{a}\t{votes['B'][code]}\n"
            for code, a in sorted(votes["A"].items())
        ),
        encoding="utf-8",
    )


def report(
    rows: Iterator[Display],
    source: Path,
    primary: dict[str, str],
    rules: tuple[str, ...],
) -> None:
    """Report cumulative credit requiring both readers and paired differences."""
    scores: dict[str, int] = {}
    same = 0
    for line in source.read_text(encoding="utf-8").splitlines():
        key, a, b = line.split()
        if key in scores or not {a, b} <= {"0", "1", "2"}:
            raise ValueError("Invalid recorded judgments")
        scores[key] = min(int(a), int(b))
        same += a == b
    results: dict[tuple[str, int], dict[str, int]] = {}
    matched = set()
    for item in rows:
        results.setdefault((item.group, item.source), {})[item.method] = scores[
            item.code
        ]
        matched.add(item.code)
    if matched != scores.keys():
        raise ValueError("Changed readings")
    print("Agreed", same, "of", len(scores))
    for group, main in primary.items():
        if sum(label == group for label, _ in results) != SIZE:
            raise ValueError("Changed number of prompts")
        for rule in rules:
            total: Counter[str] = Counter()
            for (subset, _), row in results.items():
                if subset == group:
                    actual = row[rule] == 2
                    origin = row[main] == 2
                    total["plausible"] += row[rule] >= 1
                    total["natural"] += actual
                    total[main + " only"] += origin and not actual
                    total["other only"] += actual and not origin
            print(group, rule, dict(total))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "merge", "report"])
    command = parser.parse_args().action
    if command == "prepare":
        prepare(distribute(displays(), len(RULES)), FOLDER)
    elif command == "merge":
        merge(distribute(displays(), len(RULES)), FOLDER, KEY)
    else:
        report(displays(), KEY, {"first": "oneway", "novel": "oneway"}, RULES)
