"""Test whether retaining distinctive earlier origins helps factual starts."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import PANEL
from ai.training.completion.index import ROOT, Index
from ai.training.completion.run import complete

if TYPE_CHECKING:
    from pathlib import Path


def proposals(table: Index, prompt: list[int]) -> list[int]:
    """Rank alphabetic alternatives by shared paragraphs with visible Masses."""
    cue = {
        x
        for x in prompt
        if x > 0 and table.words[x].isalnum() and table.frequency(x) < 50_000
    }
    anchors = sorted(cue, key=lambda x: (table.frequency(x), x))[:4]
    scores: dict[int, float] = {}
    for anchor in anchors:
        positions = {table.row(p) for p in table.witnesses([anchor], 1)}
        common: Counter[int] = Counter()
        for row in positions:
            common.update(
                set(table.text[table.starts[row] : table.starts[row + 1] - 1])
            )
        for x, count in common.items():
            if x not in prompt and table.words[x].isalpha():
                scores[x] = scores.get(x, 0) + count / (
                    table.frequency(anchor) + table.frequency(x)
                )
    return sorted(scores, key=lambda w: (-scores[w], w))[:300]


def rank(table: Index, prompt: list[str]) -> dict[str, list[int]]:
    """Apply the same constraints in ordinary and reflected directions."""
    codes = table.encode(prompt)
    pool = proposals(table, codes)
    period = table.ids["."]
    last = codes[-1]
    forward = [x for x in pool if table.contains([last, x])]
    return {
        "Association": pool,
        "Before": [x for x in pool if table.contains([x, last])],
        "After": forward,
        "After+End": [x for x in forward if table.contains([x, period])],
        "Same row": [x for x in forward if table.contains([last, x, period])],
        "Close": [s.word for s in complete(table, prompt, "close", 16)][:1],
    }


def evaluate(table: Index, path: Path) -> None:
    """Count only the first token of the independently supplied answer."""
    hits: Counter[str] = Counter()
    top: Counter[str] = Counter()
    answered: Counter[str] = Counter()
    total: Counter[str] = Counter()
    seen: Counter[str] = Counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        kind, raw, answer = line.split("\t")
        if kind not in {"fact", "contrast"}:
            continue
        prompt = raw.split()
        guess = rank(table, prompt)
        gold = table.encode(answer.split())[0]
        total[kind] += 1
        seen[kind] += gold > 0
        for method, options in guess.items():
            label = f"{kind} {method}"
            hits[label] += gold in options[:1]
            top[label] += gold in options[:5]
            answered[label] += bool(options)
    print(path, total, seen)
    for label, n in hits.items():
        print(label, n, top[label], answered[label], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt")
    args = parser.parse_args()
    index = Index(ROOT / "wiki" / "index")
    if args.prompt:
        for name, values in rank(index, args.prompt.split()).items():
            print(name, *(index.words[x] for x in values[:5]))
    else:
        evaluate(index, PANEL)
        evaluate(index, PANEL.with_name("replication.tsv"))
