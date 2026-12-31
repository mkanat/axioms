"""Check whether a proposed origin leads us back to its partner."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.simple.mobility.positions import entries
from ai.training.simple.mobility.train import OUT, freeze

if TYPE_CHECKING:
    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row


def select(lexicon: list[Entry], strengths: list[int], *, strict: bool) -> set[int]:
    """Return exchanges having the largest observed support in both directions."""
    by_left: defaultdict[Row, list[int]] = defaultdict(list)
    by_right: defaultdict[Row, list[int]] = defaultdict(list)
    for e, s in zip(lexicon, strengths, strict=True):
        by_left[e.x].append(s)
        by_right[e.y].append(s)

    def winner(n: int, values: list[int]) -> bool:
        return n == max(values) and (not strict or values.count(n) == 1)

    return {
        i
        for i, e in enumerate(lexicon)
        if winner(strengths[i], by_left[e.x]) and winner(strengths[i], by_right[e.y])
    }


def main() -> None:
    """Export an optional restriction of the original table, retaining its format."""
    lexicon = entries(OUT / "exchanges.tsv")
    folder = OUT / "strong"
    folder.mkdir(exist_ok=True)
    files = []
    witness: Counter[tuple[str, str]] = Counter()
    with (OUT / "witnesses.tsv").open(encoding="utf-8") as f:
        for row in f:
            x, y, *_ = row.split("\t")
            witness[(x, y)] += 1
    for label, strength in (
        ("initial", [e.support for e in lexicon]),
        ("final", [witness[(" ".join(e.x), " ".join(e.y))] for e in lexicon]),
    ):
        if any(e.support > n for e, n in zip(lexicon, strength, strict=True)):
            raise ValueError("Lost training witnesses")
        for strict in (False, True):
            keep = select(lexicon, strength, strict=strict)
            path = folder / f"{label}-{'strict' if strict else 'ties'}.tsv"
            with path.open("w", encoding="utf-8") as out:
                for i in sorted(keep):
                    e = lexicon[i]
                    print(
                        " ".join(e.x),
                        " ".join(e.y),
                        e.round,
                        e.support,
                        sep="\t",
                        file=out,
                    )
            files.append(path)
            print(path, len(keep), dict(Counter(lexicon[i].round for i in keep)))
    freeze(folder, files)


if __name__ == "__main__":
    main()
