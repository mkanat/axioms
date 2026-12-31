"""Cross-tabulate existing exact results for three ways of placing the opening."""

from __future__ import annotations

import csv
from itertools import permutations

from ai.training.editions.write.checks.audit import EDITIONS, ROOT, pairs
from ai.training.editions.write.checks.totals import RUNS, STUDY, tables


def combination(
    source: list[str], following: list[str], fields: dict[str, int], answer: list[str]
) -> int:
    """Read the three outcomes on one exact six-position task."""
    old = source[fields["strong"]].split()[:6]
    normal = old == answer
    literal = source[fields["training"]].split()[:6] == answer
    back = normal
    if old[0] == answer[0]:
        x, _, seen, span, height = map(int, source[fields["ledger"]].split(",", 5)[:5])
        if height - seen == 1 and int(following[fields["strong_first"]]) < x + span:
            back = following[fields["strong"]].split()[:5] == answer[1:]
    return normal * 4 + literal * 2 + back


def count(direction: str, split: str) -> list[int]:
    """Index the eight combinations by the bits Strong, Training, Back."""
    counts = [0] * 8
    ledger = ROOT / "write" / direction / f"{split}.tsv"
    with ledger.open(encoding="utf-8") as file:
        fields = {name: i for i, name in enumerate(next(file).split())}
        for _, target in pairs(direction, split):
            shots = [next(file).rstrip("\n").split("\t") for _ in target]
            for q in range(1, len(target) - 5):
                outcome = combination(shots[q - 1], shots[q], fields, target[q : q + 6])
                counts[outcome] += 1
        if next(file, None) is not None:
            raise ValueError("Unmatched openings")
    return counts


def show(name: str) -> None:
    """Check that all margins agree with the separately reported results."""
    split, _, flags = name.partition("-")
    given = {d: s for d, panel, s in tables(f"{name}-restart") if panel == "all"}
    path = STUDY / (name.replace("-", ".") + ".tsv")
    with path.open(encoding="utf-8") as file:
        reader = csv.DictReader(file, delimiter="\t")
        training = {
            r["pair"]: int(r["six"]) for r in reader if r["method"] == "training"
        }
    for a, b in permutations(EDITIONS, 2):
        d = f"{a}-{b}" + ("-words" if flags else "")
        n = count(d, split)
        already = given[d]
        if (
            sum(n) != already["total"]
            or sum(n[4:]) != already["normal"]
            or n[1] + n[3] != already["back_gain"]
            or n[4] + n[6] != already["back_loss"]
            or n[2] + n[3] + n[6] + n[7] != training[d]
        ):
            raise ValueError(f"Different margins on {d}")
        print(name, d, *n, flush=True)


if __name__ == "__main__":
    print("study direction 000 001 010 011 100 101 110 111")
    for run in RUNS:
        show(run)
