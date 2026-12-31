"""Repeat the scrambled-origin comparison without using evaluation labels."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict

from ai.training.corpus.tatoeba import digest
from ai.training.linked.longer.book import Book
from ai.training.linked.longer.collect import OUT
from ai.training.linked.longer.evaluate import read
from ai.training.linked.longer.panel import prompts
from ai.training.linked.longer.study import indirect, options, signature
from ai.training.linked.questions import utterances

SEEDS = range(1, 5)


def generate(part: str) -> None:
    """Keep the original first step and try four other origins in its stratum."""
    items = [t for t, _ in prompts(part)]
    book = Book(items)
    for seed in SEEDS:
        book.mapping = book.permute(seed)
        path = OUT / f"{part}-mix-{seed}.jsonl"
        with path.open("w", encoding="utf-8") as output:
            for t in items:
                direct = {signature(book, a) for a in options(book, t, book.direct(t))}
                _, _, proposal = indirect(book, t, direct, scramble=True)
                ending = proposal.ending if proposal else ()
                print(json.dumps([t, ending], ensure_ascii=False), file=output)
        print(path, digest(path), flush=True)


def score(part: str) -> None:
    """Compare successes when both procedures can supply an unseen exchange."""
    rows = utterances(part)
    tests = [t for t, _ in read(part, rows)]
    for seed in SEEDS:
        totals: dict[str, Counter[str]] = defaultdict(Counter)
        with (OUT / f"{part}-mix-{seed}.jsonl").open(encoding="utf-8") as data:
            for t, line in zip(tests, data, strict=True):
                question, ending = json.loads(line)
                if tuple(map(tuple, question)) != t.prompt:
                    raise ValueError("Question changed")
                outcome = totals[t.ids.panel]
                original = t.guesses["common_new"]
                hit = tuple(ending) in t.answers
                accurate = original in t.answers
                outcome["offered"] += bool(ending)
                outcome["exact"] += hit
                if original and ending:
                    outcome["paired"] += 1
                    outcome["common_only"] += accurate and not hit
                    outcome["mix_only"] += hit and not accurate
                    outcome["both"] += hit and accurate
        for name, counts in totals.items():
            print(name, seed, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.score:
        score(args.part)
    else:
        generate(args.part)
