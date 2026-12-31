"""Recount training recoveries and six-token writing contrasts from raw text."""

from __future__ import annotations

import argparse
from collections import Counter
from csv import DictReader
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.editions.discover.book_halves import halves
from ai.training.editions.unpaired import cohort
from ai.training.editions.unpaired.parts.design import CASES, OUT, PAIRS
from ai.training.editions.unpaired.parts.run import jobs

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.editions.unpaired.parts.design import Case
    from ai.training.editions.unpaired.parts.run import Job

type Tally = tuple[int, int, int, int, int]
PANELS = ("six", "clear", "novel", "hard", "k6_six", "k6_hard")
FIELDS = ("n", "exact", "other", "gains", "losses")


def subset(keys: list[str], case: Case) -> tuple[set[int], set[int]]:
    """Rebuild each pair of inventories in blocks of eight original line numbers."""
    side = int(case.side == "b")
    if case.unit == "books":
        names = [k.split()[0] for k in keys]
        chosen = halves(Counter(names))
        left = {i for i, book in enumerate(names) if chosen[book] == case.side}
        return left, left if case.quarters else set(range(len(keys))) - left

    def order(i: int, salt: str) -> bytes:
        return sha256(("parts-" + salt + " " + keys[i]).encode()).digest()

    ranks = sorted(range(len(keys)), key=lambda i: order(i, "keep"))
    draw = ranks[: len(keys) - len(keys) % 8]
    draw.sort(key=lambda i: (keys[i].split()[0], order(i, "draw")))
    left = set(draw[side::2])
    right = set()
    for j in range(0, len(draw), 8):
        split = j + 2 * case.quarters
        right.update(draw[j + side : split : 2])
        right.update(draw[split + 1 - side : j + 8 : 2])
    if len(left & right) != len(draw) // 8 * case.quarters:
        raise ValueError("Unexpected overlap")
    return left, right


def lines(path: Path) -> list[str]:
    """Read a text line directly from the prepared edition."""
    with path.open(encoding="utf-8") as f:
        return [" ".join(text.casefold().split()) for text in f]


def identify(path: Path, original: list[str], selected: set[int]) -> dict[str, int]:
    """Use exact text to recover original line numbers, excluding ambiguous cases."""
    frequency = Counter(original[i] for i in selected)
    if Counter(lines(path)) != frequency:
        raise ValueError("Changed inventory of available passages")
    return {original[i]: i for i in selected if frequency[original[i]] == 1}


def recoveries(
    folder: Path, left: dict[str, int], right: dict[str, int], shared: int
) -> dict[str, Tally]:
    """Match both halves of each proposal to their original line numbers."""
    old: set[int] = set()
    results: dict[str, Tally] = {}
    for name in ("first", "second", "third"):
        with (folder / f"{name}.tsv").open(encoding="utf-8") as pairs:
            choices = [
                (left[u], right[v]) for u, v in (s.rstrip().split("\t") for s in pairs)
            ]
        correct = {i for i, j in choices if i == j}
        results[name] = (
            shared,
            len(choices),
            len(correct),
            len(correct - old),
            len(old - correct),
        )
        old = correct
    return results


def check_training(pair: str) -> None:
    """Bypass the discovery indices and recover the original addresses from the texts."""
    base = OUT / pair
    root = cohort.folder(pair.split("-", maxsplit=1)[0])
    keys = [
        " ".join(s.split())
        for s in (root / "train.ids").read_text(encoding="ascii").splitlines()
    ]
    x, y = (lines(root / f"train.{e}.txt") for e in pair.split("-"))
    with (base / "recovery.tsv").open(encoding="ascii") as file:
        table = {
            (r["trial"], r["condition"]): r for r in DictReader(file, delimiter="\t")
        }
    for case in CASES:
        folder = base / case.name
        first, last = subset(keys, case)
        left = identify(folder / "left.txt", x, first)
        right = identify(folder / "right.txt", y, last)
        observed = recoveries(folder / pair / "pairs", left, right, len(first & last))
        for name, actual in observed.items():
            fields = ("shared", "pairs", "correct", "gained", "lost")
            if actual != tuple(int(table[(case.name, name)][k]) for k in fields):
                raise ValueError(f"Inconsistent correspondence at {case.name} {name}")
    print(pair, "verified training recoveries")


def answers(
    direction: str, split: str
) -> tuple[dict[int, list[bytes]], dict[str, set[int]]]:
    """Reconstruct every eligible answer using actual target text and cut number."""
    known, expected = (
        [s.split() for s in lines(cohort.folder(e) / f"{split}.{e}.txt")]
        for e in direction.split("-")
    )
    result = {}
    groups: dict[str, set[int]] = {panel: set() for panel in PANELS}
    with (cohort.OUT / direction / "positions.tsv").open("rb") as positions:
        for i, line in enumerate(positions):
            row, k, clear, novel = map(int, line.split())
            answer = expected[row][k : k + 6]
            if not k or len(answer) != 6:
                continue
            result[i] = [w.encode() for w in answer]
            groups["six"].add(i)
            if k == 6:
                groups["k6_six"].add(i)
            if clear:
                groups["clear"].add(i)
            if novel:
                groups["novel"].add(i)
            unseen = set(answer).difference(known[row], expected[row][:k])
            if clear and novel and sum(w[0].isalnum() for w in unseen) >= 2:
                groups["hard"].add(i)
                if k == 6:
                    groups["k6_hard"].add(i)
    if len(result) != sum(max(0, len(x) - 6) for x in expected):
        raise ValueError("Wrong number of six-token openings")
    return result, groups


def successes(job: Job, target: dict[int, list[bytes]]) -> dict[str, set[int]]:
    """Compare raw space-delimited tokens without the shared bit masks or key."""
    hits: dict[str, set[int]] = {}
    for condition in job.conditions:
        with job.ledger(condition).open("rb") as ledger:
            header = ledger.readline().decode().split()
            start = header.index("strong")
            methods = (
                header[start:] if condition in {"second", "remote"} else ["strong"]
            )
            columns = [
                hits.setdefault(
                    condition if w == "strong" else condition + "." + w, set()
                )
                for w in methods
            ]
            for i, line in enumerate(ledger):
                if i not in target:
                    continue
                values = line.split(b"\t")
                for col, won in enumerate(columns, start):
                    if values[col].split()[:6] == target[i]:
                        won.add(i)
    return hits


def totals(base: Path) -> list[dict[str, str]]:
    """Confirm that each pooled count is the sum of two directions and halves."""
    with (base / "trials.tsv").open(encoding="ascii") as file:
        trials = list(DictReader(file, delimiter="\t"))
    key = ("unit", "quarters", "panel", "choice", "baseline")
    counts: dict[tuple[str, ...], Counter[str]] = {}
    for row in trials:
        index = tuple(row[s] for s in key)
        data = counts.setdefault(index, Counter())
        data.update({field: int(row[field]) for field in FIELDS})
        data["trials"] += 1
    with (base / "results.tsv").open(encoding="ascii") as file:
        for row in DictReader(file, delimiter="\t"):
            data = counts.pop(tuple(row[s] for s in key))
            if data["trials"] != 4 or any(data[s] != int(row[s]) for s in FIELDS):
                raise ValueError("Invalid totals across trials")
    if counts:
        raise ValueError("Missing pooled results")
    return [r for r in trials if r["panel"] in PANELS]


def check_writing(pair: str, split: str) -> None:
    """Count hits and paired wins directly for every primary comparison."""
    trials = totals(OUT / pair)
    checked = 0
    for name in cohort.directions((pair,)):
        target, groups = answers(name, split)
        disjoint: dict[tuple[str, str], dict[str, set[int]]] = {}
        for case, job in jobs(pair):
            if job.direction != name:
                continue
            group = case.unit, case.side
            hits = successes(job, target)
            if not case.quarters:
                disjoint[group] = {k + ".disjoint": hits[k] for k in ("second", "thin")}
            hits.update(disjoint[group])
            for row in trials:
                if (row["direction"], row["unit"] + row["quarters"] + row["side"]) != (
                    name,
                    case.name,
                ):
                    continue
                sample = groups[row["panel"]]
                a, b = hits[row["choice"]] & sample, hits[row["baseline"]] & sample
                actual: Tally = len(sample), len(a), len(b), len(a - b), len(b - a)
                if actual != tuple(int(row[s]) for s in FIELDS):
                    raise ValueError(f"Wrong paired totals {row}")
                checked += 1
    if checked != len(trials) or checked != 508 * len(PANELS):
        raise ValueError("Missing writing comparison")
    print(pair, "verified", checked, "six-position comparisons")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=PAIRS)
    group = parser.parse_args().group
    check_training(PAIRS[group])
    check_writing(PAIRS[group], "dev" if group == "pilot" else "test")
