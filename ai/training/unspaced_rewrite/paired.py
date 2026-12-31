"""Check independent evidence at both ends in a new partition of training."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.unspaced_rewrite.cuts import choices, edges, positions, revised
from ai.training.unspaced_rewrite.learn import DATA, WORK, Source, read, save
from ai.training.unspaced_rewrite.score import Reference, categories
from ai.training.unspaced_rewrite.write import parse, run
from ai.training.wordspaces import stream
from ai.training.wordspaces.run import Counts

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.rephrase.exchanges import Exchange, Words
    from ai.training.unspaced_rewrite.cuts import Divisions, Votes

PART = "paired"
INNER = WORK / PART
SOURCE = Source("inferred", PART)


def prepare() -> None:
    """Start with an inner split of original training by entire linked group."""
    folder = INNER / "input"
    folder.mkdir(parents=True, exist_ok=True)
    sizes: Counter[str] = Counter()
    with (
        (DATA / "train.txt").open("rb") as raw,
        (DATA / "train.ids").open("rb") as ids,
        (DATA / "train.groups").open(encoding="ascii") as groups,
        (folder / "train.txt").open("wb") as train,
        (folder / "dev.txt").open("wb") as dev,
        (folder / "test.txt").open("wb") as test,
        (folder / "dev.ids").open("wb") as dev_ids,
        (folder / "test.ids").open("wb") as test_ids,
    ):
        for row, uid, group in zip(raw, ids, groups, strict=True):
            value = number(f"paired-cuts-{group.strip()}") % 10
            if value == 0:
                dev.write(row)
                dev_ids.write(uid)
                sizes["dev"] += 1
            elif value == 1:
                test.write(row)
                test_ids.write(uid)
                sizes["test"] += 1
            else:
                train.write(row)
                sizes["train"] += 1
    print(dict(sizes), flush=True)
    stream.segment(folder, INNER / "projected", INNER / "cache")
    save(SOURCE)
    for panel in ("dev", "test"):
        run(SOURCE, panel)


def panels(evidence: list[Exchange]) -> dict[str, Votes]:
    """Vary directions and witness counts before using the same guards."""
    both = positions(evidence)
    left: set[tuple[str, int]] = set()
    right: set[tuple[str, int]] = set()
    witnesses: Counter[tuple[str, int]] = Counter()
    for pair in evidence:
        if pair.x[0] == pair.y[0] or pair.x[-1] == pair.y[-1]:
            continue
        proposed: set[tuple[str, int]] = set()
        for p in (pair, pair.flip()):
            if len(p.y) < 2:
                continue
            if p.x[0].startswith(p.y[0]):
                prefix = p.x[0], len(p.y[0])
                proposed.add(prefix)
                left.add(prefix)
            if p.x[-1].endswith(p.y[-1]):
                suffix = p.x[-1], len(p.x[-1]) - len(p.y[-1])
                proposed.add(suffix)
                right.add(suffix)
        witnesses.update(proposed)
    panels: dict[str, Votes] = {"either": both}
    for name, selected in (
        ("prefix", left),
        ("suffix", right),
        ("six", {k for k in witnesses if both[k[0]][k[1]] >= 6}),
        ("twice", {k for k, n in witnesses.items() if n >= 2}),
        ("both", {k for k in left & right if witnesses[k] >= 2}),
    ):
        chosen: Votes = defaultdict(Counter)
        for word, at in selected:
            chosen[word][at] = both[word][at]
        panels[name] = chosen
    return panels


def derive() -> dict[str, Divisions]:
    """Keep the original frequency and single-letter criteria fixed."""
    proposals = panels([pair for pair, _ in read(SOURCE)])
    frequencies: Counter[str] = Counter()
    alone: set[str] = set()
    for row in SOURCE.rows("train"):
        frequencies.update(row)
        if len(row) == 1:
            alone.add(row[0])
    adjacent: Counter[tuple[str, str]] = Counter()
    for row in SOURCE.rows("train"):
        for a, b in pairwise(row):
            if a + b in frequencies:
                adjacent[(a, b)] += 1
    rules: dict[str, Divisions] = {"start": {}}
    for name, votes in proposals.items():
        available = choices(votes, frequencies, alone, adjacent)
        rules[name] = available["again"]
        if name == "either":
            rules["adjacent"] = available["adjacent"]
    return rules


def references(panel: str) -> tuple[dict[int, Reference], dict[int, set[Words]]]:
    """Select direct nonempty exchanges on inner holdout IDs only."""
    truth: dict[int, Reference] = {}
    with (
        (INNER / "input" / f"{panel}.ids").open(encoding="ascii") as ids,
        (INNER / "input" / f"{panel}.txt").open(encoding="utf-8") as text,
    ):
        originals = Source("given", PART).rows(panel)
        for key, raw, row in zip(ids, text, originals, strict=True):
            truth[int(key)] = Reference(
                int(key), "", 0, tuple(raw.lower().split()), row, "".join(row)
            )
    matches: dict[int, set[Words]] = defaultdict(set)
    with (DATA / "train.links").open(encoding="ascii") as lines:
        for line in lines:
            i, j, direct, _ = map(int, line.split())
            if (i in truth) != (j in truth):
                raise ValueError("Split a linked group")
            if direct and i in truth and "exchange" in categories(truth[i], truth[j]):
                matches[i].add(truth[j].projected)
                matches[j].add(truth[i].projected)
    return truth, matches


def trials(panel: str) -> Iterator[tuple[Words, Words, Words, set[Words]]]:
    """Recover source boundaries and any independent target sequences."""
    truth, targets = references(panel)
    letters = 0
    with (SOURCE.folder() / f"{panel}.tsv").open(encoding="ascii") as stream_in:
        column = next(stream_in).split().index("before")
        for k, row, line in zip(truth, SOURCE.rows(panel), stream_in, strict=True):
            field = line.split("\t")[column]
            edited = parse(field).apply(row) if k in targets and field != "-" else ()
            if edited and any("".join(edited) == "".join(t) for t in targets[k]):
                letters += 1
            yield truth[k].projected, row, edited, targets.get(k, set())
    print("Raw inputs", len(truth), "correct letters", letters, "/", len(targets))


def score(panel: str) -> None:
    """Compare inserted gap precision, whole words and a frozen rewrite."""
    rules = derive()
    words = {name: Counts() for name in rules}
    gaps = {name: Counts() for name in rules}
    whole: Counter[str] = Counter()
    rewrites: Counter[str] = Counter()
    for original, row, edited, allowed in trials(panel):
        edges_now = set(edges(row))
        needed = set(edges(original)) - edges_now
        spans = set(pairwise(edges(original)))
        for name, cuts in rules.items():
            answer = tuple(revised(row, cuts))
            marks = edges(answer)
            added = set(marks) - edges_now
            gaps[name].add(len(added & needed), len(added), len(needed))
            words[name].add(
                len(spans.intersection(pairwise(marks))), len(answer), len(original)
            )
            whole[name] += answer == original
            if edited:
                rewrites[name] += tuple(revised(edited, cuts)) in allowed
    for name, divisions in rules.items():
        print(
            name,
            len(divisions),
            gaps[name].show(),
            words[name].show(),
            whole[name],
            rewrites[name],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["prepare", "dev", "test"])
    args = parser.parse_args()
    if args.step == "prepare":
        prepare()
    else:
        score(args.step)
