"""Select matched-size training corpora before removing and rediscovering spaces."""

from __future__ import annotations

import argparse
import shutil
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.unspaced_rewrite.learn import DATA, PARTS, WORK
from ai.training.wordspaces import stream
from ai.training.wordspaces.run import letters

if TYPE_CHECKING:
    from collections.abc import Iterator


def inputs() -> Iterator[tuple[int, str, bytes]]:
    """Bring in IDs and owners for partitioning, keeping held-out rows separate."""
    with (
        (DATA / "train.txt").open("rb") as train,
        (DATA / "train.owners").open(encoding="utf-8") as owners,
        (DATA / "train.ids").open(encoding="ascii") as ids,
    ):
        for uid, owner, raw in zip(ids, owners, train, strict=True):
            yield int(uid), owner.strip(), raw


def select() -> set[int]:
    """Keep the number of non-CK rows at every length after dropping spaces."""
    sizes: Counter[int] = Counter()
    rows: dict[int, list[int]] = defaultdict(list)
    for uid, owner, raw in inputs():
        length = len(letters(raw))
        sizes[length] += owner != "CK"
        rows[length].append(uid)
    chosen: set[int] = set()
    for length, ids in rows.items():
        ids.sort(key=lambda uid: number(f"word-boundaries-{uid}"))
        chosen.update(ids[: sizes[length]])
    return chosen


def prepare() -> None:
    """Preserve the original row order in both reduced training collections."""
    chosen = select()
    a, b = WORK / "outside" / "source", WORK / "matched" / "source"
    for folder in (a, b):
        folder.mkdir(parents=True, exist_ok=True)
        for name in ("dev.txt", "test.txt"):
            shutil.copyfile(DATA / name, folder / name)
    counts_a: Counter[int] = Counter()
    counts_b: Counter[int] = Counter()
    retained = 0
    with (a / "train.txt").open("wb") as out_a, (b / "train.txt").open("wb") as out_b:
        for uid, owner, raw in inputs():
            length = len(letters(raw))
            if owner != "CK":
                counts_a[length] += 1
                out_a.write(raw)
            if uid in chosen:
                retained += owner == "CK"
                counts_b[length] += 1
                out_b.write(raw)
    if counts_a != counts_b:
        raise ValueError("Different row length profiles")
    print(
        "Rows",
        counts_a.total(),
        "letters",
        sum(n * k for k, n in counts_a.items()),
        "CK rows in matched",
        retained,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["prepare", *PARTS[1:]])
    args = parser.parse_args()
    if args.step == "prepare":
        prepare()
    else:
        folder = WORK / args.step
        stream.segment(folder / "source", folder / "projected", folder / "work")
