"""Run the same-spelling assay from the two shared corpus indices."""

from __future__ import annotations

import argparse

from ai.training.corpus.articles.index import shards
from ai.training.readings import choose, prose, records, sample, score, writing
from ai.training.readings.corpus import OUT


def execute(prefix: str, *, full: bool, linked: bool, retain: bool) -> None:
    """Keep every judgment and proposal. By default discard rebuilt position records."""
    print("Observing positions for", prefix, flush=True)
    records.collect(prefix)
    print("Comparing positions for", prefix, flush=True)
    choose.run(prefix, other=full and linked)
    if full:
        print("Writing from positions for", prefix, flush=True)
        writing.run(prefix, linked=linked)
    if linked:
        score.summarize(OUT, prefix)
    if not retain:
        for shard in shards():
            (OUT / f"{prefix}.{shard.name}.rows").unlink()
    print("Scored", prefix, flush=True)


def run(split: str, stage: str, *, retain: bool) -> None:
    """Separate the primary draw, unrelated prose and two sensitivity draws."""
    if stage in {"all", "sample"}:
        sample.run(split, [0, 1, 2])
    if stage in {"all", "primary"}:
        execute(f"{split}.0", full=True, linked=True, retain=retain)
    if stage in {"all", "prose"}:
        prose.draw(split, 0)
        execute(f"{split}.0.prose", full=True, linked=False, retain=retain)
    if stage in {"all", "redraws"}:
        for seed in (1, 2):
            execute(f"{split}.{seed}", full=False, linked=True, retain=retain)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument(
        "--stage",
        choices=["all", "sample", "primary", "prose", "redraws"],
        default="all",
    )
    parser.add_argument("--retain-rows", action="store_true")
    args = parser.parse_args()
    run(args.split, args.stage, retain=args.retain_rows)
