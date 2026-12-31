"""Export counts and paired differences without including any article text."""

from __future__ import annotations

import argparse
import json

from ai.training.parallel.articles.breadth.literal import DATA
from ai.training.parallel.articles.literal.run import NAMES

BASE = ("split", "population", "metric", "rule")
SCORES = ("agreement", "single", "copy", "transfer", "copies", *NAMES)
BOUNDS = ("available", "longest", "any_copy")
DELTA = (
    "changed",
    "wins",
    "losses",
    "net",
    "per_10000",
    "win_pages",
    "loss_pages",
    "mean_page_per_10000",
    "minus_ten",
    "minus_best",
)


def export(split: str) -> None:
    """Write all criteria and every control from the full scoring report."""
    report = json.loads((DATA / f"{split}.report.json").read_text(encoding="utf-8"))
    with (
        (DATA / f"{split}.scores.tsv").open("w", encoding="utf-8") as scores,
        (DATA / f"{split}.pairs.tsv").open("w", encoding="utf-8") as pairs,
    ):
        print(
            *BASE,
            "cuts",
            "pages",
            "first",
            "activated",
            "active_pages",
            *SCORES,
            *BOUNDS,
            file=scores,
            sep="\t",
        )
        print(*BASE, "comparison", *DELTA, file=pairs, sep="\t")
        for key, values in sorted(report.items()):
            population, metric = key.split(".")
            for rule, outcome in sorted(values["routes"].items()):
                prefix = (split, population, metric, rule)
                hits = outcome["hits"]
                print(
                    *prefix,
                    values["cuts"],
                    values["pages"],
                    values["first"],
                    outcome["activations"],
                    outcome["activated_pages"],
                    *(hits[name] for name in SCORES),
                    *(hits.get(name, "") for name in BOUNDS),
                    file=scores,
                    sep="\t",
                )
                for comparison, delta in sorted(outcome["pairs"].items()):
                    print(
                        *prefix,
                        comparison,
                        *(delta[item] for item in DELTA),
                        file=pairs,
                        sep="\t",
                    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    export(cli.parse_args().split)
