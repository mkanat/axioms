"""Discover all anonymous pairs before building editorial controls and requests."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout

from ai.training.editions.unpaired.align.run import discover
from ai.training.editions.unpaired.cohort import OUT, PILOT, TEST, directions, inputs
from ai.training.editions.unpaired.controls import anonymous
from ai.training.editions.unpaired.prompts import Exposure, prepare
from ai.training.editions.unpaired.references import references
from ai.training.editions.unpaired.seal import record


def pair_texts(pair: str) -> None:
    """Use the independent inventories for all methods without editorial access."""
    inputs(pair)
    base = OUT / pair
    discover(base / "left.txt", base / "right.txt", base / "align")
    anonymous(pair)


def run(scope: str, jobs: int) -> None:
    """Separate all unlabeled results from controls and evaluation by a manifest."""
    pairs, split = (PILOT, "dev") if scope == "pilot" else (TEST, "test")
    with ThreadPoolExecutor(max_workers=jobs) as workers:
        for pair, _ in zip(pairs, workers.map(pair_texts, pairs), strict=True):
            print("Prepared", pair, flush=True)
    path = OUT / f"{scope}.discovered.sha256"
    with path.open("w", encoding="utf-8") as f, redirect_stdout(f):
        record("discovered", pairs)
    for pair in pairs:
        references(pair)
    exposure = Exposure.build(split)
    for key in directions(pairs):
        prepare(key, split, exposure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", choices=("pilot", "test"))
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    run(args.scope, args.jobs)
