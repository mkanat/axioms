"""Present distinct texts for blind judgments after generation is complete."""

from __future__ import annotations

import argparse
from hashlib import sha256
from itertools import batched
from pathlib import Path

from ai.training.construction.engine import clean
from ai.training.construction.pairs.panel import WORK
from ai.training.corpus.prepare import ROOT, number

HERE = Path(__file__).parent


def rows(path: Path) -> list[list[str]]:
    """Read a headerless tab-separated file."""
    return [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()]


def direct(prefix: str = "") -> dict[str, str]:
    """Keep reference uses judged clear by both independent readers."""
    return {
        query: reference
        for (i, query, reference), (j, a, b) in zip(
            rows(WORK / f"{prefix}witnesses.tsv"),
            rows(HERE / f"{prefix}references.tsv"),
            strict=True,
        )
        if i == j and a == b == "Y"
    }


def controls() -> dict[str, str]:
    """Mix held-out whole rows and permuted words among the constructions."""
    reserved = {(corpus, int(i)) for _, _, corpus, i, *_ in rows(WORK / "panel.tsv")}
    available: set[str] = set()
    for corpus in ("brown", "books"):
        with (ROOT / corpus / "test.txt").open() as stream:
            for i, line in enumerate(stream):
                row = tuple(line.casefold().split())
                if (
                    (corpus, i) not in reserved
                    and 6 <= len(row) <= 16
                    and len(set(row)) == len(row)
                    and clean(row)
                ):
                    available.add(" ".join(row[:-1]) + row[-1])
    chosen = sorted(available, key=number)[:48]
    result = dict.fromkeys(chosen[:24], "original")
    for text in chosen[24:]:
        words = text[:-1].split()
        order = sorted(words, key=lambda w: number(text + w))
        if words == order:
            order.reverse()
        result[" ".join(order) + text[-1]] = "permuted"
    return result


def _pack(name: str, items: set[str], parts: int) -> None:
    """Use unrelated shuffles and stable, unique IDs for each question."""
    ordered = sorted(items, key=lambda s: number(name + "/" + s))
    records = [f"{i}\t{s}\n" for i, s in enumerate(ordered, 1)]
    (WORK / f"{name}.tsv").write_text("".join(records))
    for i, chunk in enumerate(batched(records, (len(records) + parts - 1) // parts), 1):
        (WORK / f"{name}_{i}.tsv").write_text("".join(chunk))
    print(name, len(items), sha256("".join(records).encode()).hexdigest())


def prepare(prefix: str = "", parts: int = 4) -> None:
    """Allow only relation readers to see the request and reference."""
    answers = {
        (query, text) for query, _, text, *_ in rows(WORK / f"{prefix}outputs.tsv")
    }
    texts = {text for _, text in answers}
    examples = controls()
    if not texts.isdisjoint(examples) or len(examples) != 48:
        raise ValueError("Control collision")
    _pack(prefix + "fluency", texts | examples.keys(), parts)
    clear = direct(prefix)
    _pack(
        prefix + "relation",
        {f"{q}\t{clear[q]}\t{text}" for q, text in answers if q in clear},
        parts,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--follow", action="store_true")
    mode.add_argument("--unit", action="store_true")
    mode.add_argument("--length", action="store_true")
    args = parser.parse_args()
    if args.follow:
        prepare("follow_", 2)
    elif args.length:
        prepare("length_", 4)
    elif args.unit:
        prepare("unit_", 3)
    else:
        prepare()
