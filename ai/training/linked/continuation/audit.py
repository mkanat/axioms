"""Separate transfer of an exchange from copying words, contributors, or rows."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from statistics import mean
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST
from ai.training.linked.continuation.evaluate import PRIMARY, read, tags
from ai.training.linked.continuation.movement import difference
from ai.training.linked.questions import labels, utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.continuation.evaluate import Trial
    from ai.training.linked.questions import Table, Words

type Key = tuple[int, Words]
type Edit = tuple[Words, Words]


def frames(row: Words) -> Iterator[Key]:
    """Mask zero through two consecutive tokens, marking where the gap starts."""
    for i in range(len(row) + 1):
        for width in range(min(2, len(row) - i) + 1):
            yield i, row[:i] + row[i + width :]


def nearby(targets: set[Words]) -> tuple[set[Words], set[Words]]:
    """Find any training row within one small replacement of a prompt or answer."""
    index: dict[Key, list[Words]] = defaultdict(list)
    for w in targets:
        for key in frames(w):
            index[key].append(w)
    near: set[Words] = set()
    exact: set[Words] = set()
    with (DEST / "train.txt").open(encoding="utf-8") as data:
        for line in data:
            entry = tuple(line.casefold().split())
            if entry in targets:
                exact.add(entry)
            for slot in frames(entry):
                if slot in index:
                    near.update(index.pop(slot))
    return exact, near


def change(source: Words, target: Words) -> Edit:
    """Keep the shortest contiguous distinct parts after matching literal edges."""
    left = difference(source, target)
    right = difference(source[left:][::-1], target[left:][::-1])
    return source[left : len(source) - right], target[left : len(target) - right]


def novel_size(t: Trial) -> int:
    """Fewest hidden lexical positions with Masses absent from the whole input."""
    given = set(t.query.source + t.query.prefix)
    return min(sum(w[0].isalnum() and w not in given for w in r) for r in t.answers)


def cohorts(t: Trial, rows: Table, near: set[Words]) -> Iterator[str]:
    """Use features of the question or reference only for selection."""
    if "new" not in tags(t, Counter()):
        return
    yield "new"
    members = [rows[i] for i in (t.source_id, *t.targets)]
    if all(r.words not in near for r in members):
        yield "distant"
    if all(r.owner != "CK" for r in members):
        yield "without_CK"
    if all("'" not in w for row in members for w in row.words):
        yield "no_apostrophe"
    yield "novel_" + str(min(novel_size(t), 3))


def score(label: str, group: list[Trial], rows: Table) -> None:
    """Show concentration by change and differences between the main controls."""
    outcomes: dict[Edit, list[int]] = defaultdict(list)
    counts: Counter[str] = Counter()
    for t in group:
        reference = rows[min(t.targets)].words
        pair = change(t.query.source, reference)
        hit = int(t.guesses[PRIMARY] in t.answers)
        counts["N"] += 1
        counts["exact"] += hit
        counts["multi_ref"] += len(t.answers) > 1
        counts["spelling"] += t.guesses["mass"] in t.answers
        counts["available"] += bool(t.answers & t.proposals)
        counts["new_neighbors"] += hit and bool(t.steps) and t.steps[-1][2] == 0
        outcomes[pair].append(hit)
    counts["edits"] = len(outcomes)
    counts["distinct_hits"] = sum(any(v) for v in outcomes.values())
    counts["top_5_hits"] = sum(sorted(map(sum, outcomes.values()), reverse=True)[:5])
    print(
        label, dict(counts), "per change", round(mean(map(mean, outcomes.values())), 4)
    )


def validate(part: str) -> None:
    """Verify all reference links and check for recapture from the sole training file."""
    rows = utterances(part)
    pairs = {name: set(edges) for name, edges in labels(part).items()}
    trials = list(read(part, 2, rows))
    targets: set[Words] = set()
    for t in trials:
        targets.add(t.query.source)
        for i in t.targets:
            if (min(i, t.source_id), max(i, t.source_id)) not in pairs[t.panel]:
                raise ValueError("Wrong link")
            targets.add(rows[i].words)
    exact, near = nearby(targets)
    print(
        part,
        "selected texts",
        len(targets),
        "training rows",
        len(exact),
        "near",
        len(near),
    )
    grouped: dict[str, list[Trial]] = defaultdict(list)
    for t in trials:
        for section in cohorts(t, rows, near):
            grouped[t.panel + "_" + section].append(t)
    for label, group in sorted(grouped.items()):
        score(label, group, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    validate(parser.parse_args().part)
