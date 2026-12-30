"""Compare candidates on held-out judgments and on externally rated unseen pairs."""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from random import Random

import numpy as np
from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.compiler.functions import fit, generate
from ai.inference.experiments.algorithms.compiler.functions.semantic import build

type Result = tuple[int, int, int, int]


def simlex(path: Path, labels: dict[str, int]) -> list[cases.Row]:
    """Compare different ratings within a part of speech, for shared subjects."""
    ratings: dict[tuple[int, str], dict[int, float]] = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as stream:
        for item in csv.DictReader(stream, delimiter="\t"):
            a, b = item["word1"], item["word2"]
            if a in labels and b in labels:
                i, j = labels[a], labels[b]
                ratings[(i, item["POS"])][j] = ratings[(j, item["POS"])][i] = float(
                    item["SimLex999"]
                )
    return [
        (s, a, b, 1 if x < y else -1)
        for (s, _), group in ratings.items()
        for (a, x), (b, y) in combinations(group.items(), 2)
        if x != y
    ]


def votes(path: Path, labels: dict[str, int]) -> list[cases.Row]:
    """Use the majority vote in the Three Terms Task and skip split decisions."""
    answers = []
    with path.open(encoding="utf-8", newline="") as stream:
        for item in csv.DictReader(stream):
            words = [item[k] for k in ("anchor", "target1", "target2")]
            margin = int(item["number_choice_2"]) - int(item["number_choice_1"])
            if margin and all(w in labels for w in words):
                s, a, b = (labels[w] for w in words)
                answers.append((s, a, b, 1 if margin > 0 else -1))
    return answers


def compare(
    rows: list[cases.Row], graph: build.Matrix, semantic: build.Matrix
) -> list[Result]:
    """Keep the subject ID to account for repeated judgments by subject."""
    results = []
    for s, a, b, y in rows:
        g = int(graph[(s, a)]) - int(graph[(s, b)])
        v = int(semantic[(s, a)]) - int(semantic[(s, b)])
        results.append((s, y, (g > 0) - (g < 0), (v > 0) - (v < 0)))
    return results


def report(label: str, results: list[Result]) -> None:
    """Resample whole subjects for a paired interval on exact agreement."""
    by_subject: dict[int, list[int]] = defaultdict(lambda: [0, 0])
    for s, y, g, v in results:
        by_subject[s][0] += int(y == v) - int(y == g)
        by_subject[s][1] += 1
    print(label, "questions", len(results), "subjects", len(by_subject))
    for i in (2, 3):
        print(
            ("Graph" if i == 2 else "Vector"),
            "matches",
            sum(row[i] == row[1] for row in results),
            "predicted ties",
            sum(row[i] == 0 for row in results),
        )
    counts = np.array(list(by_subject.values()))  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    rng = np.random.default_rng(8291)
    samples: list[float] = []
    for _ in range(100):
        ix = rng.integers(len(counts), size=(100, len(counts)))  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        sums = counts[ix].sum(axis=1)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        samples.extend((sums[:, 0] / sums[:, 1]).tolist())
    print("95% subject bootstrap interval", np.quantile(samples, [0.025, 0.975]))


def evaluate(path: Path, folder: Path, sim: Path, three: Path) -> None:
    """Use identical subjects in the old and new completion methods."""
    rows = cases.words(path)
    labels = {word: i for i, word in enumerate(build.labels(path))}
    seen = {(s, x) for s, a, b, _ in rows for x in (a, b)}
    seen |= {(x, s) for s, x in seen}
    table, _ = fit.load((folder / "ranks.bin").read_bytes())
    graph, _ = generate.complete(len(labels), generate.levels(rows))
    for name, questions in [
        ("SimLex", simlex(sim, labels)),
        ("Three Terms", votes(three, labels)),
    ]:
        test = [
            r
            for r in questions
            if (r[0], r[1]) not in seen and (r[0], r[2]) not in seen
        ]
        report(name, compare(test, graph, table))
    subjects = sorted({p for p, _, _, _ in rows})
    Random(612).shuffle(subjects)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Match prior split.
    all_results = []
    for fold in range(5):
        excluded = set(subjects[fold::5])
        train = [r for r in rows if r[0] not in excluded]
        held = [r for r in rows if r[0] in excluded]
        graph, _ = generate.complete(len(labels), generate.levels(train))
        table = build.predict(build.quantize(folder, train), build.THRESHOLDS)
        build.preserve(train, table)
        result = compare(held, graph, table)
        print(
            "Fold",
            fold,
            len(held),
            sum(y == g for _, y, g, _ in result),
            sum(y == v for _, y, _, v in result),
        )
        all_results.extend(result)
    report("Held out", all_results)
    print(
        "Tie matches", Counter((g == 0, v == 0) for _, y, g, v in all_results if y == 0)
    )


if __name__ == "__main__":
    evaluate(*map(Path, sys.argv[1:]))
