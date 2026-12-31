"""Transfer the frozen Brown position counts to two sets of unseen paragraphs."""

from __future__ import annotations

from collections import Counter

from ai.training.corpus.overlap import excluded
from ai.training.corpus.prepare import ROOT, mask
from ai.training.recursion.run import Case, evaluate, observe, questions, regroup


def paragraphs() -> list[Case]:
    """Apply the shared short-row mask to screened PG-19 test paragraphs."""
    folder = ROOT / "pg19"
    skip = excluded("test")
    seen = set(
        (ROOT / "brown/train.txt").read_text(encoding="utf-8").casefold().splitlines()
    )
    cases: list[Case] = []
    ordinal: Counter[str] = Counter()
    with (
        (folder / "test.txt").open(encoding="utf-8") as rows,
        (folder / "test.ids").open(encoding="utf-8") as ids,
    ):
        for index, (doc, row) in enumerate(zip(ids, rows, strict=True)):
            name = doc.strip()
            if name in skip:
                continue
            position = mask(row.split(), name, ordinal[name])
            ordinal[name] += 1
            text = row.casefold().strip()
            if position is None or text in seen:
                continue
            seen.add(text)
            words = text.split()
            pair = words[position - 1], words[position + 1]
            cases.append(Case(str(index), pair, words[position], name))
    return cases


if __name__ == "__main__":
    data = observe(ROOT / "brown/train.txt")
    groups = regroup(data, regroup(data, {}))
    for corpus, cases in (
        ("wiki", questions(ROOT / "wiki/test.tsv")),
        ("pg19", paragraphs()),
    ):
        print(corpus, len(cases), "blanks in", len({c.doc for c in cases}), "documents")
        evaluate(data, cases, {}, "0", "")
        evaluate(data, cases, groups, "2", "")
