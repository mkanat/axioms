"""Summarize replicated comparisons and check complete article coverage."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from statistics import mean

from ai.training.allpairs.collections.run import RULES

from .run import RESERVE, SCALES, WORK, audit


def points(counts: Counter[str], rule: str) -> int:
    """Use half points to avoid floating point ambiguity on signs."""
    return 2 * counts[rule + "+"] + counts[rule + "="]


def report(split: str, expected: int) -> None:
    """Print pooled and equal-article percentages, gains, losses and signs."""
    baseline: dict[tuple[str, str], int] = {}
    for scale in SCALES:
        groups: dict[tuple[str, str], list[Counter[str]]] = defaultdict(list)
        trials: dict[tuple[str, str], int] = {}
        with (WORK / f"{scale}.{split}.jsonl").open(encoding="utf8") as stream:
            for line in stream:
                doc, condition, summary = json.loads(line)
                trials[(doc, condition)] = summary.get("all", {}).get("n", 0)
                for group, record in summary.items():
                    groups[(condition, group)].append(Counter(record))
        if len(trials) != 2 * expected or (baseline and baseline != trials):
            raise ValueError(f"Missing or changed articles for {split} {scale}")
        baseline = trials
        for (condition, group), documents in sorted(groups.items()):
            total: Counter[str] = Counter()
            for doc_counts in documents:
                total.update(doc_counts)
            for rule in RULES:
                differences = (points(c, "tree") - points(c, rule) for c in documents)
                signs = Counter((d > 0) - (d < 0) for d in differences)
                hits, ties, misses = (total[rule + suffix] for suffix in "+=-")
                if hits + ties + misses != total["n"]:
                    raise ValueError("Scoring mismatch")
                paired = [total[rule + "->tree" + str(x)] for x in (2, 1, -1, -2)]
                if 2 * paired[0] + paired[1] - paired[2] - 2 * paired[3] != points(
                    total, "tree"
                ) - points(total, rule):
                    raise ValueError("Paired change mismatch")
                pooled = 50 * points(total, rule) / total["n"]
                balanced = mean(50 * points(c, rule) / c["n"] for c in documents)
                print(
                    split,
                    scale,
                    condition,
                    group,
                    rule,
                    total["n"],
                    hits,
                    ties,
                    misses,
                    f"{pooled:.3f}",
                    f"{balanced:.3f}",
                    *paired,
                    len(documents),
                    signs[1],
                    signs[0],
                    signs[-1],
                    sep="\t",
                )


def main() -> None:
    """Report the official test and screened holdout by default."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-unscreened", action="store_true")
    args = parser.parse_args()
    print(
        "split scale condition group rule n hits ties misses pooled balanced gain half_gain half_loss loss articles higher equal lower".replace(
            " ", "\t"
        )
    )
    report("test", 59)
    report("screened", RESERVE - len(audit()))
    if args.include_unscreened:
        report("train", RESERVE)


if __name__ == "__main__":
    main()
