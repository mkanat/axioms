"""Keep all English rows except one owner's, or match that exact length profile."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.rephrase.exchanges import BASE, DATA

if TYPE_CHECKING:
    from collections.abc import Iterator

NAMES = ("no_ck", "matched")


def training() -> Iterator[tuple[str, str, str]]:
    """Use owners and IDs to select data, then discard them before discovery."""
    with (
        (DATA / "train.txt").open(encoding="utf-8") as texts,
        (DATA / "train.ids").open(encoding="utf-8") as ids,
        (DATA / "train.owners").open(encoding="utf-8") as owners,
    ):
        for line, uid, owner in zip(texts, ids, owners, strict=True):
            yield line, uid.strip(), owner.strip()


def partition() -> None:
    """Keep equal numbers of utterances at every token length."""
    for name in NAMES:
        (BASE / name).mkdir(parents=True, exist_ok=True)
    sizes: Counter[int] = Counter()
    available: dict[int, list[str]] = defaultdict(list)
    with (BASE / "no_ck/train.txt").open("w", encoding="utf-8") as out:
        for line, uid, owner in training():
            n = len(line.split())
            available[n].append(uid)
            if owner != "CK":
                sizes[n] += 1
                out.write(line)
    print(
        "Without CK",
        sizes.total(),
        "rows",
        sum(k * v for k, v in sizes.items()),
        "tokens",
        flush=True,
    )
    selected: set[str] = set()
    for length, ids in available.items():
        ids.sort(key=lambda uid: number("rephrase:" + uid))
        selected.update(ids[: sizes[length]])
    check: Counter[int] = Counter()
    ck = 0
    with (BASE / "matched/train.txt").open("w", encoding="utf-8") as out:
        for line, uid, owner in training():
            if uid in selected:
                check[len(line.split())] += 1
                ck += owner == "CK"
                out.write(line)
    if check != sizes:
        raise ValueError("Unmatched training data")
    print("With CK", check.total(), "rows including", ck, "by CK", flush=True)


def main() -> None:
    """Prepare comparison corpora or rerun a single experiment on both."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["prepare", "discover", "dev", "test"])
    args = parser.parse_args()
    if args.step == "prepare":
        partition()
        return
    tasks = (
        [["exchanges"], ["optional"], ["positions"]]
        if args.step == "discover"
        else [["study", args.step], ["compose", "--panel", args.step]]
    )
    for name in NAMES:
        print("Running", name, flush=True)
        for module, *rest in tasks:
            subprocess.run(
                [sys.executable, "-m", "ai.training.rephrase." + module, *rest],
                env={**os.environ, "REPHRASE_TRAIN": name},
                check=True,
            )


if __name__ == "__main__":
    main()
