"""Scale the same observed columns through the full PG-19 training corpus."""

from __future__ import annotations

import argparse
import json
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import asdict
from itertools import accumulate
from statistics import median
from typing import TYPE_CHECKING

from ai.training.corpus.overlap import excluded
from ai.training.corpus.prepare import ROOT, mask, number
from ai.training.mobility.run import HEADER, Results, growth
from ai.training.mobility.scale import Projection, question, score

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.mobility.scale import Question

PG = ROOT / "pg19"
TRAIN = PG / "train.txt"
LOG = ROOT / "mobility" / "pg19.jsonl"
# The supplementary Brown check in ../corpus/overlap.md found these passages.
BROWN_MATCHES = {"cd16", "cg17", "ck11"}


def candidates() -> Iterator[tuple[str, int, str, int]]:
    """Use shared Brown masks and the same eligibility rule on PG paragraphs."""
    with (ROOT / "brown" / "test.tsv").open(encoding="utf-8") as source:
        for line in source:
            doc, i, slot, text = line.split("\t")
            yield doc, int(i), text.casefold(), int(slot)
    with (
        (PG / "test.txt").open(encoding="utf-8") as rows,
        (PG / "test.ids").open(encoding="utf-8") as ids,
    ):
        for i, (line, raw) in enumerate(zip(rows, ids, strict=True)):
            doc = raw.strip()
            slot_pg = mask(line.split(), doc, i)
            if slot_pg is not None:
                yield doc, i, line.casefold(), slot_pg


def sample(
    pool: list[tuple[str, int, str, int]], training: Iterable[str]
) -> tuple[dict[str, list[Question]], int]:
    """Screen against the full training set before taking a fixed quota per book."""
    counts = Counter(text for _, _, text, _ in pool)
    eligible = {text for text, n in counts.items() if n == 1}
    eligible.difference_update(line.casefold() for line in training)

    by_doc: dict[str, list[tuple[int, str, int]]] = defaultdict(list)
    for doc, i, text, slot in pool:
        if text in eligible:
            by_doc[doc].append((number(f"sample/{doc}/{i}"), text, slot))
    result: dict[str, list[Question]] = {}
    for doc, items in sorted(by_doc.items()):
        quota = 10 if doc.startswith("pg") else 15
        if len(items) >= quota:
            result[doc] = []
            for _, text, slot in sorted(items)[:quota]:
                row = text.split()
                target, row[slot] = row[slot], ""
                result[doc].append(question(row, slot, target))
    return result, len(eligible)


def checkpoints(
    questions: dict[str, list[Question]], rows: Iterator[str], limits: tuple[int, ...]
) -> Iterator[tuple[Projection, int]]:
    """Grow the same columns. Finish the paragraph containing each cutoff."""
    matrix = Projection(
        pair for group in questions.values() for origins, _ in group for pair in origins
    )
    initial = 0
    progress = 10**8
    for limit in limits:
        while matrix.tokens < limit:
            line = next(rows, None)
            if line is None:
                raise ValueError("Not enough tokens to reach the requested checkpoint")
            matrix.observe(line.casefold().split())
            if matrix.tokens >= progress:
                print(matrix.tokens, "tokens processed", flush=True)
                progress += 10**8
        if not initial:
            initial = (1 << len(matrix.bits)) - 1
        yield matrix, initial


def generate(questions: dict[str, list[Question]], ends: list[int]) -> None:
    """Retain every document's results for the overlap sensitivity check."""
    limits = (10**6, 10**7, 10**8, 10**9, ends[-1])
    LOG.parent.mkdir(exist_ok=True)
    with TRAIN.open(encoding="utf-8") as rows, LOG.open("w", encoding="utf-8") as log:
        for matrix, initial in checkpoints(questions, rows, limits):
            print(
                matrix.tokens,
                "tokens",
                len(matrix.bits),
                "types",
                bisect_left(ends, matrix.tokens) + 1,
                "books",
                flush=True,
            )
            for doc, group in questions.items():
                scores, unseen = score(matrix, group, initial)
                for name, result in scores.items():
                    print(
                        json.dumps((matrix.tokens, doc, name, unseen, asdict(result))),
                        file=log,
                    )
            log.flush()


def paragraphs(books: list[str]) -> Iterator[str]:
    """Read a disjoint section of the prepared book order."""
    for book in books:
        with (PG / "parts" / book).open(encoding="utf-8") as source:
            yield from source


def compare_blocks(
    questions: dict[str, list[Question]], books: list[str], omit: set[str]
) -> None:
    """Repeat the first two cutoffs with ten different starting books."""
    groups: dict[str, list[Question]] = defaultdict(list)
    for doc, group in questions.items():
        if doc not in omit:
            groups["pg19" if doc.startswith("pg") else "brown"].extend(group)
    print(HEADER)
    for i in range(10):
        section = books[i * len(books) // 10 : (i + 1) * len(books) // 10]
        for matrix, initial in checkpoints(groups, paragraphs(section), (10**6, 10**7)):
            for name, prompts in groups.items():
                scores, _ = score(matrix, prompts, initial)
                scores["radius1"].report(f"{i + 1}/{name}/{matrix.tokens}")


def paired(before: list[float], after: list[float]) -> None:
    """Compare widths on exactly the blanks with positive initial credit."""
    growth(before, after)
    # A hit's credit is the reciprocal of its candidate count.
    widths = [
        (round(1 / first), round(1 / last))
        for first, last in zip(before, after, strict=True)
        if first
    ]
    if widths:
        larger = sum(b > a for a, b in widths)
        print(
            f"Larger sets for {larger}/{len(widths)} initial hits.",
            "Medians",
            median(a for a, _ in widths),
            "and",
            median(b for _, b in widths),
        )


def report(omit: set[str]) -> None:
    """Pool document results, optionally leaving out the audited books."""
    totals: dict[tuple[int, str, str], Results] = defaultdict(Results)
    unknown: Counter[tuple[int, str]] = Counter()
    changes: dict[str, dict[str, list[float]]] = {
        "brown": defaultdict(list),
        "pg19": defaultdict(list),
    }
    with LOG.open(encoding="utf-8") as log:
        for line in log:
            n, doc, name, unseen, values = json.loads(line)
            if doc not in omit:
                corpus = "pg19" if doc.startswith("pg") else "brown"
                result = Results(**values)
                totals[(n, corpus, name)].combine(result)
                if name == "radius1":
                    unknown[(n, corpus)] += unseen
                    changes[corpus][doc].append(sum(result.credits))
    for (n, corpus), unseen in unknown.items():
        print(n, corpus, unseen, "unseen answers")
    print(HEADER)
    for (n, corpus, name), total in totals.items():
        total.report(f"{n}/{corpus}/{name}")
    for group, docs in changes.items():
        by_size = [
            total.credits
            for (_, corpus, method), total in totals.items()
            if corpus == group and method == "radius1"
        ]
        if by_size:
            down = sum(series[-1] < series[0] for series in docs.values())
            print(group, f"Adjacent credit fell in {down} of {len(docs)} documents.")
            paired(by_size[0], by_size[-1])


def main() -> None:
    """Measure the full prefixes, replay by book, or vary the early prefixes."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--report-only", action="store_true", help="Read saved per-document results"
    )
    mode.add_argument(
        "--blocks",
        action="store_true",
        help="Compare the first two checkpoints across ten disjoint blocks",
    )
    parser.add_argument(
        "--include-flagged",
        action="store_true",
        help="Include documents set aside by the passage overlap audit",
    )
    args = parser.parse_args()
    omit = set() if args.include_flagged else excluded("test") | BROWN_MATCHES
    if not args.report_only:
        with TRAIN.open(encoding="utf-8") as source:
            questions, eligible = sample(list(candidates()), source)
        print(
            f"{eligible} eligible masks. Selected {len(questions)} documents.",
            flush=True,
        )
        with (PG / "books.tsv").open(encoding="utf-8") as ledger:
            books = [r.split("\t") for r in ledger if r.startswith("train\t")]
        if args.blocks:
            compare_blocks(questions, [r[1] for r in books], omit)
            return
        generate(questions, list(accumulate(int(r[3]) for r in books)))
    report(omit)


if __name__ == "__main__":
    main()
