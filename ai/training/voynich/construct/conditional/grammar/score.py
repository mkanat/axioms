"""Collect blind ballots and estimate outcomes on the original depth questions."""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from .prepare import HERE, TMP, digest


def read(path: Path) -> list[dict[str, str]]:
    """Read the saved table."""
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def collect() -> None:
    """Validate packet ballots and show disagreements without votes."""
    result = []
    disputes = []
    for i in range(5):
        lines = (TMP / f"p{i}").read_text().splitlines()
        votes = []
        for reader in "ab":
            chunks = (TMP / f"{reader}{i}").read_text().splitlines()
            ballot = ""
            for j, line in enumerate(chunks):
                num, grades = line.split()
                if not (
                    int(num) == j
                    and len(grades) == min(10, len(lines) - 10 * j)
                    and (set(grades) <= set("PFU"))
                ):
                    raise ValueError("Invalid reviewer block")
                ballot += grades
            if not (len(ballot) == len(lines)):
                raise ValueError("Wrong packet length")
            votes.append(ballot)
        for display, a, b in zip(lines, *votes, strict=True):
            label, text = display.split(" ", 1)
            key = digest(text)[:16]
            result.append(f"{key}\t{i}\t{label}\t{a}\t{b}\n")
            if a != b:
                disputes.append((key, text))
    (HERE / "votes.tsv").write_text("id\tpacket\tline\ta\tb\n" + "".join(result))
    (TMP / "disputes").write_text(
        "".join(
            f"{i // 10:03}.{i % 10} {text}\n" for i, (_, text) in enumerate(disputes)
        )
    )
    print(len(result), len(disputes))


def judgments() -> dict[str, str]:
    """Use the lead review only for split decisions."""
    rows = read(HERE / "votes.tsv")
    split = [r["id"] for r in rows if r["a"] != r["b"]]
    lead = ""
    for i, line in enumerate((HERE / "lead.txt").read_text().splitlines()):
        num, grades = line.split()
        if not (int(num) == i):
            raise ValueError("Unexpected lead block number")
        if not (len(grades) == min(10, len(split) - 10 * i)):
            raise ValueError("Wrong lead block size")
        if not (set(grades) <= set("PFU")):
            raise ValueError("Unknown lead grade")
        lead += grades
    result = {r["id"]: r["a"] for r in rows}
    if not (len(result) == len(rows)):
        raise ValueError("Duplicate display ID")
    result.update(zip(split, lead, strict=True))
    return result


def check(sample: list[dict[str, str]]) -> None:
    """Reconcile all strata against the original English comparisons."""
    strata = Counter((r["sample"], r["fold"], r["path"]) for r in sample)
    counts: Counter[tuple[str, str, int, str]] = Counter()
    seen = set()
    for r in sample:
        s, f, h = r["sample"], r["fold"], r["path"]
        if not (
            strata[(s, f, h)]
            == int(r["draw"])
            == min(40 if s == "large" else 8, int(r["population"]))
        ):
            raise ValueError("Inconsistent stratum size")
        if (s, f, h) not in seen:
            seen.add((s, f, h))
            for d, c in enumerate(h, 2):
                counts[(s, f, d, c)] += int(r["population"])
    for r in read(HERE.parent / "depth/scores.tsv"):
        if (
            r["mode"] == "count"
            and r["group"] == "all"
            and r["sample"] not in {"eva", "joined"}
        ):
            for col, c in zip(("right", "wrong", "abstain"), "RAT", strict=True):
                if not (
                    counts[(r["sample"], r["panel"], int(r["depth"]), c)] == int(r[col])
                ):
                    raise ValueError("Choices differ from the depth report")


def main() -> None:
    """Estimate paired changes with each stratum restored to its size."""
    sample = read(HERE / "sample.tsv")
    check(sample)
    grades = judgments()
    if not (set(grades) == {r["id"] for r in sample}):
        raise ValueError("Sample and ballots disagree")
    print(Counter(grades.values()))
    stats: dict[tuple[str, str, int], dict[str, float]] = defaultdict(
        lambda: defaultdict(float)
    )
    for r in sample:
        s, f, h = r["sample"], r["fold"], r["path"]
        g = grades[r["id"]]
        w = int(r["population"]) / int(r["draw"])
        for group, fold in [(s, f), ("full" if s == "large" else "small", "all")]:
            before = "T"
            for d, c in enumerate(h, 2):
                outcome = "P" if c == "R" else "T" if c == "T" else g
                t = stats[(group, fold, d)]
                t["n"] += w
                t["exact" if c == "R" else outcome] += w
                if c == "R" and g == "P":
                    t["valid_rival"] += w
                if d > 2:
                    if before != "P" and outcome == "P":
                        t["gain"] += w
                    if before == "P" and outcome != "P":
                        t["loss"] += w
                    if c != h[d - 3] and g == "U" and c == "A":
                        t["up"] += w
                    if c != h[d - 3] and g == "U" and h[d - 3] == "A":
                        t["down"] += w
                before = outcome
    cols = [
        "n",
        "exact",
        "P",
        "F",
        "U",
        "T",
        "valid_rival",
        "gain",
        "loss",
        "down",
        "up",
    ]
    with (HERE / "results.tsv").open("w") as out:
        print("sample", "fold", "depth", *cols, "percent", sep="\t", file=out)
        for key, t in sorted(stats.items()):
            if not (abs(sum(t[c] for c in cols[1:6]) - t["n"]) < 1e-05):
                raise ValueError("Outcome totals do not reconcile")
            print(
                *key,
                *(f"{t[c]:.3f}" for c in cols),
                f"{100 * (t['exact'] + t['P']) / t['n']:.5f}",
                sep="\t",
                file=out,
            )


if __name__ == "__main__":
    if "collect" in sys.argv:
        collect()
    else:
        main()
