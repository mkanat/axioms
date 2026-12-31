"""Transfer the same English row choices to unseen PG-19 utterances."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.corpus.overlap import excluded
from ai.training.corpus.prepare import number
from ai.training.utterances.measure import absent, cases
from ai.training.utterances.observe import DATA, MARKS, MAX_WORDS, OUT
from ai.training.utterances.run import tables
from ai.training.utterances.study import Trial, earlier_rules, panel, predict
from ai.training.utterances.visible import answer, choose, starts

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.measure import Row

PG = ROOT / "pg19"


def segments(text: str, width: int) -> Iterator[tuple[int, list[str]]]:
    """Take whole intervals between paragraph Start or a mark and the next mark."""
    start = 0
    words = text.casefold().split()
    for i, w in enumerate(words):
        if w in MARKS:
            if i - start > width and all(t[0].isalnum() for t in words[start:i]):
                yield start, words[start : i + 1]
            start = i + 1


def prompts(width: int, book: Index) -> list[Trial]:
    """Exclude full text present in English training, then take distinct openings."""
    held_out = excluded("test")
    unique: dict[str, tuple[int, Trial]] = {}
    eligible = reused = 0
    with (
        (PG / "test.ids").open(encoding="utf-8") as ids,
        (PG / "test.txt").open(encoding="utf-8") as texts,
    ):
        for row, (doc, text) in enumerate(zip(ids, texts, strict=True)):
            label = doc.strip()
            if label in held_out:
                continue
            for offset, body in segments(text, width):
                eligible += 1
                if not absent(book, " ".join(body)):
                    reused += 1
                    continue
                prompt = " ".join(body[:width])
                rank = number(f"{label} {row} {offset}")
                item = Trial(rank, row, label, prompt, " ".join(body[width:]))
                if prompt not in unique or rank < unique[prompt][0]:
                    unique[prompt] = rank, item
    print(
        width,
        eligible,
        "eligible",
        reused,
        "reused",
        len(unique),
        "retained",
        len({q.owner for _, q in unique.values()}),
        "books",
        flush=True,
    )
    return [q for _, q in sorted(unique.values())]


def combined(
    book: Index, items: list[Trial], width: int
) -> Iterator[tuple[Trial, Row]]:
    """Add the two-change projection only at the six-word cut."""
    visible = [(q.uid, q.prompt) for q in items]
    results = predict(book, visible, width, OUT)
    if width == 4:
        yield from zip(items, results, strict=True)
        return
    codes = [tuple(book.encode(p.split())) for _, p in visible]
    changes = tables()
    selected = choose(changes, starts(book, width), codes, width)
    for p, q, r in zip(codes, items, results, strict=True):
        offers = {
            label: scores["walk"]
            for label, _, scores in answer(book, changes, p, selected.get(p, {}))
        }
        r["joint"] = offers.get("paired", "")
        r["combined"] = r["joint"] or r["oneway"] or offers.get("separate", "")
        yield q, r


def expected(width: int, weights: Counter[int]) -> None:
    """Show the Tatoeba counts expected at the same reference lengths."""
    totals: Counter[int] = Counter()
    direct: Counter[int] = Counter()
    copy: Counter[int] = Counter()
    next_word: Counter[int] = Counter()
    for q, r in cases(OUT, panel("test", width), f"test-{width}", earlier=False):
        n = min(MAX_WORDS + 1, width + len(q.target.split()) - 1)
        totals[n] += 1
        direct[n] += r["oneway"] == q.target
        copy[n] += r["copy"] == q.target
        next_word[n] += r["oneway"].split()[:1] == q.target.split()[:1]
    for label, counts in (("next", next_word), ("exact", direct), ("copy", copy)):
        print(
            "expected",
            label,
            round(sum(k * counts[n] / totals[n] for n, k in weights.items()), 2),
        )


def transfer(width: int, workers: int) -> None:
    """Score open first choices at fixed cuts with no PG-19 evidence."""
    book = Index(DATA / "index")
    norm = Index(OUT / "normalized")
    items = prompts(width, norm)
    earlier = earlier_rules(DATA / "index", [(q.uid, q.prompt) for q in items], workers)
    stats: dict[str, Counter[str]] = defaultdict(Counter)
    lengths: Counter[int] = Counter()
    seen: Counter[str] = Counter()
    recovered: dict[str, Counter[str]] = defaultdict(Counter)
    with (OUT / f"prose-{width}.tsv").open("w", encoding="utf-8") as logs:
        for (q, row), baseline in zip(
            combined(book, items, width), earlier, strict=True
        ):
            if baseline["uid"] != str(q.uid) or row["uid"] != str(q.uid):
                raise ValueError("Out of order")
            lengths[min(MAX_WORDS + 1, width + len(q.target.split()) - 1)] += 1
            seen[q.owner] += 1
            row.update(baseline)
            for label in (
                "copy",
                "oneway",
                "walk",
                "joint",
                "combined",
                "nearest",
                "close",
            ):
                if label not in row:
                    continue
                target = row[label]
                c = stats[label]
                c["answered"] += bool(target)
                c["next"] += target.split()[:1] == q.target.split()[:1]
                c["exact"] += target == q.target
                if target == q.target:
                    c["new exact"] += absent(norm, target)
                    recovered[label][q.owner] += 1
                c["three+"] += target == q.target and len(q.target.split()) >= 4
                c["change"] += target != row["copy"]
                c["gain"] += target == q.target and row["copy"] != q.target
                c["loss"] += target != q.target and row["copy"] == q.target
            print(
                q.owner,
                q.group,
                q.prompt,
                q.target,
                *(row[k] for k in stats),
                sep="\t",
                file=logs,
            )
    for label, c in stats.items():
        print(label, dict(c))
        print(label, "books with a match", len(recovered[label]))
    print("most prompts", seen.most_common(1))
    print("lengths", dict(lengths))
    expected(width, lengths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    for cut in (4, 6):
        transfer(cut, args.workers)
