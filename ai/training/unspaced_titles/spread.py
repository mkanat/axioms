"""Control how widely the underlying letter recounts sample the same source."""

from __future__ import annotations

from itertools import islice

from ai.training.boundaries.run import STRIDE
from ai.training.unspaced_titles.bare import RAW
from ai.training.unspaced_titles.run import OUT, discover, freeze
from ai.training.wordspaces.stream import divide

ALTERNATE = RAW / "spread"


def main() -> None:
    """Divide just the two training samples using the spread recounts."""
    OUT.mkdir(parents=True, exist_ok=True)
    source = OUT / "sample.letters"
    inferred = OUT / "sample.txt"
    with (RAW / "train.letters").open("rb") as rows, source.open("wb") as out:
        out.writelines(islice(rows, 0, None, STRIDE // 2))
    divide(ALTERNATE, source, inferred)
    with source.open("rb") as before, inferred.open("rb") as after:
        if any(a != b.replace(b" ", b"") for a, b in zip(before, after, strict=True)):
            raise ValueError("Letter projection changed")
    rules = discover(inferred, 2)
    for split in ("dev", "test"):
        freeze(ALTERNATE / f"{split}.txt", rules, OUT / f"{split}.spread.tsv")


if __name__ == "__main__":
    main()
