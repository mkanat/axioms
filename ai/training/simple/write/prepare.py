"""Supply paired training rows or a stream revealing one additional word at a time."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

SOURCE = ROOT / "simple"
WORK = SOURCE / "write"
SPLITS = ("calibrate", "dev", "reserve", "test")
PARTS = (*SPLITS, *("different-" + x for x in SPLITS))
GROUPS = (
    "ordinary",
    "strict",
    "hidden",
    "matched",
    "kept",
    "shift",
    "sequence",
    "verified",
)


def rows(path: Path) -> Iterator[str]:
    """Keep punctuation. The source has already tokenized the letters."""
    with path.open(encoding="utf-8") as f:
        for line in f:
            raw = line.strip()
            if "\t" in raw or "  " in raw:
                raise ValueError("Noncanonical row")
            yield raw.casefold()


def stream(part: str, root: Path = SOURCE) -> Iterator[tuple[int, str, str]]:
    """Identify each nonempty pair by its original zero-based ordinal."""
    other = part.startswith("different-")
    if other:
        part = part.removeprefix("different-")
        root /= "different"
    a = rows(root / f"{part}.en.txt")
    b = rows(root / f"{part}.simple.txt")
    for i, (left, right) in enumerate(zip(a, b, strict=True)):
        if left and right:
            yield i, left, right


def discover(root: Path, group: str) -> dict[int, int]:
    """Recover the pairs inferred without title information, or matching controls."""
    stem = "train.hidden" if group in {"hidden", "kept"} else "train"
    added = group in {"sequence", "verified"}
    if added:
        stem = "train.sequence"
    found: dict[int, int] = {}
    selected: set[int] = set()
    with (root / "align" / f"{stem}.pairs.tsv").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            page, j, _, mutual, strict = map(int, line.split())
            if i != page:
                raise ValueError("Inconsistent article order")
            if j >= 0 and (mutual if added else strict):
                if j in selected:
                    raise ValueError("Repeated Simple article in a reciprocal table")
                selected.add(j)
                found[i] = i if group in {"kept", "matched", "verified"} else j
    return found


def pairs(root: Path, group: str) -> Iterable[tuple[int, int, str, str]]:
    """Ordinary pairs, their permutations, and pairings recovered from unlabelled rows."""
    if group == "ordinary":
        for i, left, right in stream("train", root):
            yield i, i, left, right
        return
    train = list(stream("train", root))
    where = {i: s for i, _, s in train}
    ids = discover(root, group) if group != "shift" else {}
    for n, (i, left, _) in enumerate(train):
        j = train[n - 1][0] if group == "shift" else ids.get(i, -1)
        if j in where:
            yield i, j, left, where[j]


def training(group: str, root: Path = SOURCE) -> None:
    """Build only the training observations, with article names excluded."""
    folder = root / "write"
    folder.mkdir(parents=True, exist_ok=True)
    n = a = b = 0
    with TemporaryDirectory(dir=folder) as name:
        temp = Path(name)
        with (
            (temp / "maps").open("w", encoding="utf-8") as mapping,
            (temp / "pairs").open("w", encoding="utf-8") as f,
        ):
            for i, j, left, right in pairs(root, group):
                a += len(left.split())
                b += len(right.split())
                n += 1
                print(i, j, sep="\t", file=mapping)
                print(left, right, sep="\t", file=f)
        if not n:
            raise ValueError("Missing observations")
        for key in ("maps", "pairs"):
            (temp / key).replace(folder / f"{group}.{key}")
    print(group, n, "paired rows,", a, "source and", b, "second positions")


def openings(part: str, root: Path = SOURCE) -> None:
    """Each initial request contains just the ordinary text, then one word is revealed."""
    folder = root / "write"
    folder.mkdir(parents=True, exist_ok=True)
    n = a = b = 0
    with TemporaryDirectory(dir=folder) as name:
        temp = Path(name) / "requests"
        with temp.open("w", encoding="utf-8") as f:
            for i, left, right in stream(part, root):
                a += len(left.split())
                n += 1
                print(i, left, sep="\t", file=f)
                for x in right.split():
                    print("+", x, sep="\t", file=f)
                    b += 1
        if not n:
            raise ValueError("Missing questions")
        temp.replace(folder / f"{part}.questions")
    print(part, n, "paired rows,", a, "source and", b, "nonempty openings")


def main() -> None:
    """Do not combine the partitions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("train", *PARTS))
    parser.add_argument("--group", choices=GROUPS, default="ordinary")
    args = parser.parse_args()
    if args.part == "train":
        training(args.group)
    elif args.group == "ordinary":
        openings(args.part)
    else:
        parser.error("Only apply grouping to training")


if __name__ == "__main__":
    main()
