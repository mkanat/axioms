"""Show what the decisive cells made possible, and replay two complete paths."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from .run import DATA, HOME, STUDIES, TMP, clues, read, seal, training
from .score import join, signs

if TYPE_CHECKING:
    from .score import Case


def summary(cases: list[Case]) -> list[int]:
    """Check revision-only decisions and the hindsight opportunity bound."""
    docs: Counter[str] = Counter()
    wins = losses = hits = 0
    opportunity: Counter[int] = Counter()
    available: Counter[int] = Counter()
    limits = (2, 4, 64)
    for example in cases:
        r = example.prompt
        answer = r.full if r.one else r.near
        hits += answer == example.gold
        diff = int(answer == example.gold) - int(r.near == example.gold)
        docs[example.document] += diff
        wins += diff > 0
        losses += diff < 0
        for k in limits:
            opened = r.decisive.get(example.gold, 100) <= k
            available[k] += opened
            opportunity[k] += opened or r.near == example.gold
    return [
        hits,
        wins,
        losses,
        *signs(docs),
        *(available[n] for n in limits),
        *(opportunity[n] for n in limits),
    ]


def trace(number: int) -> None:
    """Scan all original Brown rows anew for a selected test question."""
    folder = DATA / "brown"
    result = join("brown", "test")["both"][number].prompt
    vocab = training("brown")
    words = {v: w for w, v in vocab.items()}
    doc, row, p, text = read(folder / "test.tsv")[number].split("\t")
    labels = clues(text.split(), int(p), vocab, "both")
    path = [(d, words[v]) for k, (d, v) in enumerate(labels) if (result.path >> k) & 1]
    print(number, doc, row, p, path)
    used: set[str] = set()
    for i, (source, raw) in enumerate(
        zip(read(folder / "train.ids"), read(folder / "train.txt"), strict=True)
    ):
        line = raw.casefold().split()
        for pos, w in enumerate(line):
            if w.isalpha() and all(
                0 <= pos + d < len(line) and line[pos + d] == v for d, v in path
            ):
                print(source, i, pos, w)
                if vocab[w] != result.full:
                    raise ValueError("Wrong answer")
                used.add(source)
    if len(used) != result.docs:
        raise ValueError("Different document support")
    print(
        "pooled",
        result.pooled,
        "near",
        words[result.near],
        "one",
        words.get(result.one, "-"),
        "actual",
        text.split()[int(p)],
    )


def main() -> None:
    """Read only the sealed forecasts and the original observations."""
    with (HOME / "review.tsv").open("w", encoding="utf-8") as out:
        print(
            *[
                "split",
                "corpus",
                "view",
                "revised",
                "vs_near_plus",
                "vs_near_minus",
                "docs_plus",
                "docs_minus",
                "docs_equal",
                "available_one",
                "available_two",
                "available_full",
                "either_one",
                "either_two",
                "either_full",
            ],
            file=out,
            sep="\t",
        )
        for split in ("dev", "test"):
            if seal(TMP / split, split) != (HOME / f"{split}.sha256").read_text(
                encoding="utf-8"
            ):
                raise ValueError("Unsealed prediction")
            for corpus in STUDIES:
                for view, cases in join(corpus, split).items():
                    print(split, corpus, view, *summary(cases), file=out, sep="\t")
    trace(104)
    trace(1345)


if __name__ == "__main__":
    main()
