"""Repeat the alignment independently and hide a spelling family to check its location."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.fetch import DEST as NEW
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.corpus.revisions.controls import (
    Record,
    collections,
    common,
)
from ai.training.corpus.revisions.prepare import DEST, SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.revisions.controls import Article, Support

SAMPLES = {"dev": 8, "test": 8, "train": 1024}


def priority(kind: str, value: str | int) -> int:
    """Choose articles, rows and marker spellings using different explicit salts."""
    return int.from_bytes(
        hashlib.sha256(f"revisions/{kind}/{value}".encode()).digest()[:8]
    )


class Source(NamedTuple):
    """Keep coordinates for lookup and checking, never for choosing partners."""

    old: int
    new: int
    x: Article
    y: Article


def sample(split: str, old: Articles, divisor: int) -> Iterator[Source]:
    """Read only new pages chosen using the article ID, before seeing any pair."""
    chosen = {
        code: i
        for i, code in enumerate(old.ids)
        if priority("page-check", code) % divisor == 0
    }
    with (NEW / f"{split}.pages").open("rb") as rows, Paragraphs(split) as later:
        for raw in rows:
            code, _, _, _, a, b, _ = raw.split(b"\t", 6)
            if (number := chosen.get(int(code))) is None or a == b:
                continue
            page = old.at(number)
            x = [tuple(row.split()) for row in old.paragraphs(page)]
            y = [tuple(later.text(k).split()) for k in range(int(a), int(b))]
            yield Source(page.first, int(a), x, y)


class Marker(NamedTuple):
    """One unseen shared alphabetic Mass per old paragraph."""

    row: int
    target: int
    shared: int
    targets: int


def markers(x: Article, y: Article) -> list[Marker]:
    """Ask about positions in y only after the masked alignment is complete."""
    rows: dict[int, list[tuple[int, int]]] = defaultdict(list)
    for (word,), (i, _), (j, _) in common(x, y, 1, masked=True):
        if word.isalpha():
            rows[i].append((priority("marker", word), j))
    return [
        Marker(i, min(row)[1], len(row), len({j for _, j in row}))
        for i, row in sorted(rows.items())
    ]


def predictions(i: int, methods: dict[str, Support]) -> dict[str, int]:
    """Apply comparable position choices and cutoffs before inspecting a marker."""
    ordered = methods["ordered"]
    m, n = len(ordered.x), len(ordered.y)
    candidates = {
        "ordinal": i if i < n else -1,
        "relative": ((2 * i + 1) * n) // (2 * m),
    }
    for k, table in methods.items():
        candidates[k] = table.pick(i).row
        if k != "words":
            state = table.assess(i)
            candidates[k + "_retained"] = candidates[k] if state == "retained" else -1
            candidates[k + "_coverage"] = (
                candidates[k] if state in {"margin", "reciprocal", "retained"} else -1
            )
    guess = candidates["ordered_retained"]
    candidates["neighbor"] = (
        (guess + 1 if guess + 1 < n else guess - 1) if guess >= 0 and n > 1 else -1
    )
    return candidates


type Score = dict[tuple[str, str], Counter[str]]


def kinds(question: Marker, source: Source, *, first: bool) -> Iterator[str]:
    """Keep information about multiple legitimate destinations and order changes."""
    i, j = question.row, question.target
    different = source.x[i] != source.y[j]
    yield "all"
    yield "changed" if different else "same"
    if first:
        yield "one_per_page"
    if i != j:
        yield "moved"
        if different:
            yield "changed_moved"
    if question.targets > 1:
        yield "divided"
    elif question.shared >= 2:
        yield "two_agree"
    else:
        yield "single"


def score(cases: list[str], target: int, chosen: dict[str, int], scores: Score) -> None:
    """Compare on the same opportunities, including methods that elect to abstain."""
    final = chosen["ordered_retained"]
    for name, reply in chosen.items():
        for case in cases:
            row = scores[(case, name)]
            row["n"] += 1
            row["offered"] += reply >= 0
            row["correct"] += reply == target
            row["wrong"] += reply >= 0 and reply != target
            row["only_here"] += reply == target and final != target
            row["only_retained"] += reply != target and final == target
            if final >= 0:
                row["kept"] += 1
                row["also_offered"] += reply >= 0
                row["also_correct"] += reply == target
                row["different"] += reply != final
                row["won"] += reply == target and final != target
                row["lost"] += reply != target and final == target


def check_source(source: Source, scores: Score, stats: Counter[str]) -> list[Record]:
    """Use separate full and masked tables to isolate the two comparisons."""
    stats["pages"] += 1
    stats["old"] += len(source.x)
    stats["new"] += len(source.y)
    complete = collections(source.x, source.y, hide=False)["ordered"]
    expected = list(complete.records(source.old, source.new))
    for i in range(len(source.x)):
        stats["full_" + complete.assess(i)] += 1
    masked = collections(source.x, source.y, hide=True)
    for i in range(len(source.x)):
        stats["masked_" + masked["ordered"].assess(i)] += 1
    guesses = {i: predictions(i, masked) for i in range(len(source.x))}
    inquiries = markers(source.x, source.y)
    if inquiries:
        first = min(inquiries, key=lambda q: priority("first", source.old + q.row))
        stats["queried_pages"] += 1
        for item in inquiries:
            stats["queried_rows"] += 1
            cases = list(kinds(item, source, first=item == first))
            score(cases, item.target, guesses[item.row], scores)
    return expected


def evidence(split: str, earlier: set[int]) -> list[Record]:
    """Read each stored row whose old paragraph belongs to the sampled pages."""
    result = []
    with (DEST / f"{split}.evidence.tsv").open("rb") as rows:
        for line in rows:
            if int(line.partition(b"\t")[0]) in earlier:
                result.append(Record(*map(int, line.split())))
    return result


def report(scores: Score) -> None:
    """Publish paired counts per opportunity, retaining explicit denominators."""
    fields = (
        "n",
        "offered",
        "correct",
        "wrong",
        "only_here",
        "only_retained",
        "kept",
        "also_offered",
        "also_correct",
        "different",
        "won",
        "lost",
    )
    print("group", "method", *fields, sep="\t")
    for (label, method), row in sorted(scores.items()):
        print(label, method, *(row[key] for key in fields), sep="\t")


def audit(split: str) -> None:
    """Check the sampled sources with no labels from any other evaluation."""
    old = Articles(split)
    previous: set[int] = set()
    expected = []
    scores: Score = defaultdict(Counter)
    stats: Counter[str] = Counter()
    for source in sample(split, old, SAMPLES[split]):
        previous.update(range(source.old, source.old + len(source.x)))
        expected.extend(check_source(source, scores, stats))
    if sorted(expected) != evidence(split, previous):
        raise ValueError("Independent alignment differs from published rows")
    dest = DEST / f"{split}.audit.tsv"
    with dest.open("w", encoding="ascii") as file:
        for label, n in sorted(stats.items()):
            print(label, n, sep="\t", file=file)
    report(scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    audit(parser.parse_args().split)
