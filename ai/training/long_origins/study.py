"""Test earlier origins on unseen, naturally occurring paragraph fragments."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.completion.positions import cases
from ai.training.completion.run import LIMIT
from ai.training.corpus.overlap import excluded
from ai.training.long_origins.origins import METHODS, document_ends, predict

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.long_origins.origins import Decision

OUT = ROOT / "long_origins"
SIZES = ("cases", "alpha", "answered", "capped")
FIELDS = (
    "hits",
    "alpha_hits",
    "changed",
    "wins",
    "losses",
    "alpha_wins",
    "alpha_losses",
    "capped_wins",
    "capped_losses",
)
type Case = tuple[str, list[str], str]


def prompts(index: Index, study: str) -> Iterator[Case]:
    """Apply all selection rules before considering the next token."""
    if study == "starts":
        yield from cases(index)
        return
    folder = ROOT / ("wiki" if study == "wiki" else "pg19")
    split = "dev" if study == "dev" else "test"
    skip: set[str] = set() if study == "wiki" else excluded(split)
    width = 12 if study == "dev" else 16
    seen: set[tuple[str, ...]] = set()
    with (
        (folder / f"{split}.txt").open(encoding="utf-8") as rows,
        (folder / f"{split}.ids").open(encoding="utf-8") as ids,
    ):
        for doc_id, raw in zip(ids, rows, strict=True):
            doc = doc_id.rstrip()
            if doc in skip:
                continue
            words = raw.casefold().split()
            offsets = (
                range(13, len(words), width + 1)
                if study == "wiki"
                else [0 if study == "dev" else 24]
            )
            for start in offsets:
                target = start + width
                if len(words) < target or not words[target - 1].isalpha():
                    continue
                prompt = words[start:target]
                identity = tuple(prompt)
                if identity in seen:
                    continue
                seen.add(identity)
                if index.contains(index.encode(prompt)):
                    continue
                yield doc, prompt, words[target] if len(words) > target else ""


def trace(index: Index, choice: Decision | None) -> str:
    """Save evidence for auditing decisions locally without shipping text."""
    if not choice:
        return "-"
    columns = ",".join(map(str, choice.extra))
    rows = ",".join(map(str, choice.rows))
    return f"{index.words[choice.word]}|{columns}|{rows}"


def score(
    counts: Counter[str],
    guesses: dict[str, Decision],
    target: int,
    *,
    alpha: bool,
    capped: bool,
) -> None:
    """Retain misses and abstentions in every denominator."""
    counts["cases"] += 1
    counts["alpha"] += alpha
    counts["answered"] += bool(guesses)
    counts["capped"] += capped
    if not guesses:
        return
    local = guesses["nearest"].word
    for rule in METHODS:
        word = guesses[rule].word
        hit = word == target
        win = word != local and hit
        loss = word != local and local == target
        counts[f"{rule}_hits"] += hit
        counts[f"{rule}_alpha_hits"] += hit and alpha
        counts[f"{rule}_changed"] += word != local
        counts[f"{rule}_wins"] += win
        counts[f"{rule}_losses"] += loss
        counts[f"{rule}_alpha_wins"] += win and alpha
        counts[f"{rule}_alpha_losses"] += loss and alpha
        counts[f"{rule}_capped_wins"] += win and capped
        counts[f"{rule}_capped_losses"] += loss and capped


def study_cases(study: str) -> None:
    """Audit a split with the same training index for every comparison."""
    corpus = "wiki" if study == "wiki" else "pg19"
    index = Index(ROOT / corpus / "index")
    ends = document_ends(corpus, index)
    by_doc: dict[str, Counter[str]] = defaultdict(Counter)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{study}.txt").open("w", encoding="utf-8") as stream:
        print("doc", "prompt", "target", *METHODS, sep="\t", file=stream)
        for i, (doc, words, expected) in enumerate(prompts(index, study), 1):
            prefix = index.encode(words)
            result = predict(index, ends, prefix)
            score(
                by_doc[doc],
                result,
                index.encode([expected])[0],
                alpha=expected.isalpha(),
                capped=len(index.witnesses(prefix, 3)) > LIMIT,
            )
            print(
                doc,
                " ".join(words),
                expected,
                *(trace(index, result.get(k)) for k in METHODS),
                sep="\t",
                file=stream,
            )
            if i % 2000 == 0:
                print(study, i, flush=True)
    totals: Counter[str] = Counter()
    for row in by_doc.values():
        totals.update(row)
    print(study, len(by_doc), *(totals[k] for k in SIZES))
    with (OUT / f"{study}.tsv").open("w", encoding="utf-8") as data:
        print("doc", "method", *SIZES, *FIELDS, sep="\t", file=data)
        for method in METHODS:
            keys = [*SIZES, *(f"{method}_{field}" for field in FIELDS)]
            print(method, *(totals[k] for k in keys))
            for doc, row in by_doc.items():
                print(doc, method, *(row[k] for k in keys), sep="\t", file=data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=["dev", "starts", "interior", "wiki"])
    study_cases(parser.parse_args().study)
