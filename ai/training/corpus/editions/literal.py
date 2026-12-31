"""Find complete repeated verses with punctuation, digits and compound words retained."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.editions import books
from ai.training.corpus.editions.audit import counts
from ai.training.corpus.editions.lookup import DEST, EDITIONS
from ai.training.corpus.editions.overlap import Match, projected
from ai.training.corpus.prepare import ROOT


def read(split: str, source: str) -> list[Match]:
    """Read only full matches. All positions here count punctuation."""
    with (DEST / f"{split}.literal-{source}.tsv").open(encoding="utf-8") as f:
        return [Match.parse(line) for line in f]


def search(source: str) -> None:
    """Compare both held-out texts in one scan, keeping only whole occurrences."""
    targets = ("test",) if source == "dev" else ("dev", "test")
    data = {split: list(projected(split, literal=True)) for split in targets}
    questions = [q for part in data.values() for q in part]
    with TemporaryDirectory(dir=DEST) as directory:
        scratch = Path(directory)
        if source == "pg19":
            index = ROOT / "pg19" / "index"
        else:
            index = scratch
            books.stream(source, index, literal=True)
        hits, n, total = books.scan(questions, index, scratch, literal=True)
        if source == "pg19" and (n, total) != (37_304_246, 2_379_580_332):
            raise ValueError("Wrong PG-19 corpus")
        results = iter(hits)
        for split, part in data.items():
            kept: list[Match] = []
            for q in part:
                h = next(results)
                if not h or h.count != len(q.words):
                    continue
                if source != "pg19":
                    row, e = divmod(h.source, len(EDITIONS))
                    h = h._replace(source=row, version=EDITIONS[e])
                kept.append(h)
            out = DEST / f"{split}.literal-{source}.tsv"
            temp = scratch / out.name
            temp.write_text("".join(h.tsv() + "\n" for h in kept), encoding="utf-8")
            temp.replace(out)
            print(split, source, *counts(kept), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    args = parser.parse_args()
    print("split source addresses texts", *EDITIONS)
    search("train")
    search("dev")
    if args.books:
        search("pg19")
