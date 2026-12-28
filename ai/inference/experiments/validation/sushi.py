"""Offline evaluation using complete human rankings in SUSHI set A."""

from __future__ import annotations

import argparse
import json
from bisect import insort
from collections import Counter
from dataclasses import replace
from functools import cmp_to_key
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean, stdev
from zipfile import ZipFile

from ai.inference.tools.audit.audit import Index, Row, audit
from ai.inference.tools.labeler.assistant import Assistant

ITEMS: list[str] = [str(i) for i in range(10)]
PAIRS = list(combinations(ITEMS, 2))
ANCHOR = "person"

type Pair = tuple[str, str]
type Ranking = list[str]


def orders(path: Path) -> list[Ranking]:
    """Validate all rankings from the original archive without extracting files."""
    with ZipFile(path) as archive:
        header, *lines = (
            archive.read("sushi3-2016/sushi3a.5000.10.order").decode().splitlines()
        )
    rankings = [line.split()[2:] for line in lines]
    if (
        header.split() != ["10", "1"]
        or len(rankings) != 5000
        or any(sorted(order) != ITEMS for order in rankings)
    ):
        raise ValueError("Expected 5,000 complete SUSHI set A rankings")
    return rankings


def answer(order: Ranking, left: str, right: str) -> str:
    """Use precedence in the recorded order as the reference answer."""
    return "left" if order.index(left) < order.index(right) else "right"


def verify_proofs(train: list[Row], test: list[Row]) -> None:
    """Independently check reachability, shortest length and every cited record."""
    # NetworkX is an optional untyped dependency supplied by PyTorch.
    import networkx as nx  # pyrefly: ignore[untyped-import]  # ruff: ignore[import-outside-top-level]

    def endpoints(row: Row) -> tuple[Pair, Pair]:
        left, right = (row.anchor, row.left), (row.anchor, row.right)
        return (left, right) if row.answer == "left" else (right, left)

    graph = nx.DiGraph()
    graph.add_edges_from(endpoints(row) for row in train)
    index = Index(train, local=True)
    lengths: Counter[int] = Counter()
    for row in test:
        start, end = endpoints(row)
        inferred, proof = index.infer(row)
        try:
            length = nx.shortest_path_length(graph, start, end)  # pyrefly: ignore[partially-unknown-type]
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            if inferred is not None or proof:
                raise ValueError("Proof without a path") from None
            lengths[0] += 1
            continue
        if inferred != row.answer or len(proof) != length:
            raise ValueError("Wrong conclusion or proof length")
        for record in proof:
            src, dest = endpoints(train[record - 1])
            if src != start:
                raise ValueError("Broken proof")
            start = dest
        if start != end:
            raise ValueError("Wrong proof endpoint")
        lengths[len(proof)] += 1
    print("Proof lengths (0 means unresolved)", dict(sorted(lengths.items())))


def benchmark_audit(rankings: list[Ranking], *, verify: bool) -> None:
    """Evaluate an observed win-rate predictor on a random comparison split."""
    rng = Random(381)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
    margins: Counter[Pair] = Counter()
    train: list[Row] = []
    test: list[Row] = []
    for number, order in enumerate(rankings):
        user = f"user{number}"
        wins = dict.fromkeys(ITEMS, 0)
        games = wins.copy()
        pairs = rng.sample(PAIRS, len(PAIRS))
        for left, right in pairs[:36]:
            label = answer(order, left, right)
            train.append(Row(user, left, right, label))
            margins[(left, right)] += 1 if label == "left" else -1
            wins[left if label == "left" else right] += 1
            games[left] += 1
            games[right] += 1
        for left, right in pairs[36:]:
            delta = wins[left] * games[right] - wins[right] * games[left]
            prediction = (
                rng.choice(["left", "right"])
                if delta == 0
                else ("left" if delta > 0 else "right")
            )
            test.append(Row(user, left, right, answer(order, left, right), prediction))
    if verify:
        verify_proofs(train, test)
    report = audit(train, test, local=True)
    if report["direct"]["count"] or report["contradictory"]["count"]:
        raise ValueError("Expected no repeats or conflicts")
    population = [
        replace(
            row, prediction="left" if margins[(row.left, row.right)] > 0 else "right"
        )
        for row in test
    ]
    print(
        json.dumps(
            {"win_rate": report, "majority": audit(train, population, local=True)},
            indent=2,
        )
    )


def recover(order: Ranking, items: Ranking, prior: list[Pair], method: str) -> int:
    """Count new comparisons, giving each strategy exactly the same known facts."""
    session = Assistant(items, anchor=ANCHOR)
    cache: dict[Pair, str] = {}

    def record(left: str, right: str) -> str:
        label = answer(order, left, right)
        cache[(left, right)] = label
        cache[(right, left)] = "right" if label == "left" else "left"
        session.add(ANCHOR, left, right, label)
        return label

    for left, right in prior:
        record(left, right)

    def compare(left: str, right: str) -> int:
        label = (
            cache.get((left, right))
            if method == "cache"
            else session.infer(ANCHOR, left, right)
        )
        return -1 if (label or record(left, right)) == "left" else 1

    if method == "assistant":
        while (question := session.next_question()) is not None:
            _, left, right = question
            if session.infer(*question) is not None:
                raise ValueError("Redundant question")
            record(left, right)
        recovered = [item for group in session.rankings()[ANCHOR] for item in group]
    elif method == "bisect":
        recovered: Ranking = []
        key = cmp_to_key(compare)
        for item in items:
            insort(recovered, item, key=key)
    else:
        recovered = sorted(items, key=cmp_to_key(compare))
    if recovered != order:
        raise ValueError(f"Incorrect ranking from {method}")
    return len(cache) // 2 - len(prior)


def benchmark_labeler(rankings: list[Ranking], known: int) -> None:
    """Compare the assistant to Python sorting routines with cache and inference."""
    rng = Random(933)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
    counts: dict[str, list[int]] = {
        name: [] for name in ("cache", "sorted", "bisect", "assistant")
    }
    for order in rankings:
        items = rng.sample(ITEMS, len(ITEMS))
        prior = rng.sample(PAIRS, known)
        for method, results in counts.items():
            results.append(recover(order, items, prior, method))
    print(f"Starting with {known} judgments, {len(rankings)} rankings")
    for method, results in counts.items():
        saved = [a - b for a, b in zip(results, counts["assistant"], strict=True)]
        margin = 1.96 * stdev(saved) / len(saved) ** 0.5
        print(
            f"{method:10} {sum(results):6} {mean(results):.4f}  saved per ranking {mean(saved):.4f} ± {margin:.4f}"
        )


def main() -> None:
    """Print audit scores and paired question savings from the same archive."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument(
        "--verify", action="store_true", help="cross-check all proofs with NetworkX"
    )
    args = parser.parse_args()
    rankings = orders(args.archive)
    benchmark_audit(rankings, verify=args.verify)
    for known in (0, 12):
        benchmark_labeler(rankings, known)


if __name__ == "__main__":
    main()
