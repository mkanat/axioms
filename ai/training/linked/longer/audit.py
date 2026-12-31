"""Check copies of prompts, references and completions in the training file."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from statistics import mean
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST
from ai.training.linked.continuation.audit import change, nearby
from ai.training.linked.longer.evaluate import PRIMARY, read
from ai.training.linked.questions import utterances

if TYPE_CHECKING:
    from ai.training.linked.longer.evaluate import Trial
    from ai.training.linked.questions import Table, Words


def score(t: Trial, rows: Table, seen: set[Words], near: set[Words]) -> Counter[str]:
    """Count successes away from neighbors and recapture among generated texts."""
    s: Counter[str] = Counter(N=1)
    a, p = t.prompt
    away = a not in near and all(rows[i].words not in near for i in t.ids.targets)
    s["apart"] += away
    for mode in ("base", "short", PRIMARY, "common_new", "mix_new"):
        end = t.guesses[mode]
        s[mode + "_seen"] += bool(end) and p + end in seen
        s[mode + "_apart"] += away and end in t.answers
    supplied = p + t.guesses[PRIMARY]
    if len(t.new(t.guesses[PRIMARY])) >= 3:
        s["long"] += 1
        s["long_seen"] += supplied in seen
    return s


def report(part: str) -> None:
    """Remove close text and give each observed reference exchange equal weight."""
    rows = utterances(part)
    trials = [a for a, _ in read(part, rows)]
    refs = {rows[i].words for t in trials for i in (t.ids.source, *t.ids.targets)}
    exact, near = nearby(refs)
    print(
        part,
        "sources and targets",
        len(refs),
        "verbatim",
        len(exact),
        "near",
        len(near),
    )
    requested = {
        t.prompt.prefix + end for t in trials for end in t.guesses.values() if end
    }
    with (DEST / "train.txt").open(encoding="utf-8") as data:
        seen = requested.intersection(tuple(line.casefold().split()) for line in data)
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    exchange: dict[tuple[str, str], dict[tuple[Words, Words], list[int]]] = {}
    for t in trials:
        s = score(t, rows, seen, near)
        edits = change(t.prompt.source, rows[min(t.ids.targets)].words)
        for cohort in ["all", "new"] if t.required() else ["all"]:
            k = (t.ids.panel, cohort)
            totals[k].update(s)
            exchange.setdefault(k, {}).setdefault(edits, []).append(
                int(t.guesses[PRIMARY] in t.answers)
            )
    for key, counts in sorted(totals.items()):
        values = exchange[key]
        print(
            *key,
            dict(counts),
            "distinct",
            len(values),
            "per change",
            round(mean(map(mean, values.values())), 4),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    report(parser.parse_args().part)
