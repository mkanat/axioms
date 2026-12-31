"""Compare earlier origins on a disjoint set of unseen paragraph openings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import OUT, trials
from ai.training.completion.index import ROOT, Index
from ai.training.completion.run import Evidence, aligned_rows, choose
from ai.training.corpus.overlap import excluded

if TYPE_CHECKING:
    from collections.abc import Iterator

SOURCES = ("pg1m", "pg10m", "pg100m", "pg1000m", "pg19")
METHODS = ("count", "nearest", "backward", "paired", "local", "paragraph")


def cases(full: Index) -> Iterator[tuple[str, list[str], str]]:
    """Screen using whole books and visible prefixes alone at every scale."""
    skip = excluded("test")
    seen = {tuple(words) for _, words, _ in trials("pg19")}
    counts: Counter[str] = Counter()
    with (
        (ROOT / "pg19" / "test.txt").open(encoding="utf-8") as rows,
        (ROOT / "pg19" / "test.ids").open(encoding="utf-8") as ids,
    ):
        for doc_id, raw in zip(ids, rows, strict=True):
            doc = doc_id.rstrip()
            if doc in skip:
                continue
            words = raw.casefold().split(maxsplit=13)
            if len(words) < 12 or not words[11].isalpha():
                continue
            prompt = words[:12]
            identity = tuple(prompt)
            if identity in seen:
                counts["previous"] += 1
                continue
            seen.add(identity)
            if full.contains(full.encode(prompt)):
                counts["train"] += 1
                continue
            counts["kept"] += 1
            yield doc, prompt, words[12] if len(words) > 12 else ""
    print("Visible-prefix selection", dict(counts), flush=True)


def next_mass(table: Index, prefix: list[int]) -> dict[str, int]:
    """Keep the final three positions and the candidate witnesses fixed."""
    if prefix[-1] <= 0:
        return {}
    prior = set(prefix[:-3]) - {0, -1}
    origins = set(sorted(prior, key=lambda w: (table.frequency(w), w))[:5])
    observations = list(aligned_rows(table, prefix, origins))
    nearest: list[Evidence] = []
    backwards: list[Evidence] = []
    for obs in observations:
        pos = obs.pos
        start = table.starts[obs.row]
        fixed = sum(
            x == table.text[pos - j]
            for j, x in enumerate(reversed(prefix[-3:]), 1)
            if pos - j >= start
        )
        reversed_count = sum(
            x == table.text[pos - j]
            for j, x in enumerate(prefix[:-3], 4)
            if pos - j >= start
        )
        nearest.append(Evidence(obs.word, obs.row, pos, fixed, obs.shared))
        backwards.append(
            Evidence(obs.word, obs.row, pos, fixed + reversed_count, obs.shared)
        )
    result: dict[str, int] = {}
    for method, rows, rule in (
        ("count", observations, "count"),
        ("nearest", nearest, "paired"),
        ("backward", backwards, "paired"),
        ("paired", observations, "paired"),
        ("local", nearest, "paragraph"),
        ("paragraph", observations, "paragraph"),
    ):
        chosen = choose(rows, set(), rule)
        if chosen:
            result[method] = chosen.word
    return result


def study(source: str) -> None:
    """Record per-book counts, including misses, abstentions and ties."""
    full = Index(ROOT / "pg19" / "index")
    table = full if source == "pg19" else Index(ROOT / source / "index")
    directory = OUT / source
    directory.mkdir(exist_ok=True, parents=True)
    by_book: dict[str, Counter[str]] = defaultdict(Counter)
    for i, (doc, words, expected) in enumerate(cases(full), 1):
        prefix = table.encode(words)
        guesses = next_mass(table, prefix)
        report = by_book[doc]
        report["cases"] += 1
        report["alpha"] += expected.isalpha()
        report["answered"] += bool(guesses)
        report["unknown"] += prefix[-1] < 0
        correct = table.encode([expected])[0]
        report["unknown_target"] += correct < 0
        for method in METHODS:
            hit = guesses.get(method) == correct
            report[method] += hit
            report[f"{method}_alpha"] += hit and expected.isalpha()
        if i % 2000 == 0:
            print(source, i, flush=True)
    totals: Counter[str] = Counter()
    for result in by_book.values():
        totals.update(result)
    print(source, len(by_book), dict(totals))
    columns = sorted(totals)
    records = ["\t".join(["doc", *columns])]
    for book, row in by_book.items():
        records.append("\t".join([book, *(str(row[k]) for k in columns)]))
    (directory / "origins.tsv").write_text("\n".join(records) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=SOURCES)
    study(parser.parse_args().source)
