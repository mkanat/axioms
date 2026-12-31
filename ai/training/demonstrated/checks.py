"""Vary demonstration counts and isolate repeats, contributors and unseen contexts."""

from __future__ import annotations

import argparse
import random
from collections import Counter, defaultdict
from statistics import mean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.demonstrated.alignment import (
    OUT,
    align,
    ancestors,
    derive,
    extract,
    load,
)
from ai.training.demonstrated.choice import (
    Context,
    Positions,
    combine,
    context,
    proposals,
    unlinked,
)
from ai.training.demonstrated.study import Request, first, panel

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.demonstrated.alignment import Corpus, Pair, Seeds, Table, Text


class Draw(NamedTuple):
    """Hold the English observations fixed while changing the number of links."""

    sample: int
    steps: int
    trials: int
    successes: int
    covered: int
    types: int


type Tests = dict[str, list[Request]]


def sizes(corpus: Corpus, tests: Tests, index: Positions) -> None:
    """Repeat nested draws of the direct English links in five independent orders."""
    totals: dict[tuple[str, int, int], list[Draw]] = defaultdict(list)
    for s in range(5):
        order = corpus.direct.copy()
        random.Random(s).shuffle(order)  # ruff: ignore[suspicious-non-cryptographic-random-usage] -- Reproducible controls.
        for size in [100, 1000, 10000, 50000, len(order)]:
            if s and size == len(order):
                continue
            seeds = extract(corpus.rows, order[:size])
            table = derive(seeds, 2)
            for layer in (0, 2):
                choices = proposals(table, layer, clean=True)
                for tag, queries in tests.items():
                    outputs = first(index, queries, choices, "signed")
                    hits = [q for q in queries if outputs[q.span] == q.desired]
                    available = sum(bool(outputs[q.span]) for q in queries)
                    types = len({q.relation for q in hits})
                    totals[(tag, size, layer)].append(
                        Draw(s, layer, len(queries), len(hits), available, types)
                    )
        print("Draw", s, flush=True)
    for key, values in sorted(totals.items()):
        print(
            "size",
            *key,
            values[0].trials,
            *(
                mean(getattr(a, k) for a in values)
                for k in ("successes", "covered", "types")
            ),
            min(r.successes for r in values),
            max(r.successes for r in values),
            flush=True,
        )


def anchors(train: Corpus, seeds: Seeds) -> set[tuple[Pair, str, str]]:
    """Mark an exchange as locally repeated if both immediate origins are unchanged."""
    ends = set()
    for relation, support in seeds.items():
        for i, j in support:
            source = train.rows[i].text
            n, part, _ = align(source, train.rows[j].text)
            around = context(source, n, len(part))
            ends.add((relation, around.left, around.right))
    return ends


class Screen(NamedTuple):
    """Define screens before any prediction is examined."""

    known: set[tuple[Pair, str, str]]
    seeds: Seeds
    corpus: Corpus
    positions: Positions

    def groups(self, q: Request) -> Iterator[str]:
        """Ask about the weight of repeated templates and prolific contributors."""
        yield "all"
        a, b = self.corpus.rows[q.source], self.corpus.rows[q.target]
        users = {a.owner, b.owner}
        separate = len(users) == 2 and r"\N" not in users and "CK" not in users
        novel = (q.relation, q.span.left, q.span.right) not in self.known
        if "CK" not in users:
            yield "without_ck"
        elif len(users) == 1:
            yield "ck_only"
        if separate:
            yield "authors"
        if q.relation not in self.seeds:
            yield "new"
        if novel:
            yield "new_context"
        if not self.positions.place(
            Context(q.span.left, q.desired, q.span.right)
        ).together:
            yield "new_joint"
        named = any(w in {"tom", "mary"} for w in a.text + b.text)
        if separate and novel and not named and abs(q.source - q.target) > 100:
            yield "strict"


def compare(
    index: Positions, queries: list[Request], models: Table
) -> dict[str, dict[Context, Text]]:
    """Apply each comparison to the same visible material."""
    base = proposals(models, 0, clean=True)
    linked = proposals(models, 2, clean=True)
    text = unlinked(clean=True)
    return {
        "count": first(index, queries, base, "count"),
        "base": first(index, queries, base, "signed"),
        "linked": first(index, queries, linked, "signed"),
        "text": first(index, queries, text, "signed"),
        "all": first(index, queries, combine(linked, text), "signed"),
    }


def breakdown(tag: str, queries: list[Request], screen: Screen, table: Table) -> None:
    """Compare ranks on the exact same references, preserving method disagreements."""
    guesses = compare(screen.positions, queries, table)
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    occurrences = Counter(q.relation for q in queries)
    heavy = {k for k, _ in occurrences.most_common(10)}
    for q in queries:
        labels = list(screen.groups(q))
        if q.relation not in heavy:
            labels.append("drop_ten")
        wins = {
            method: offers[q.span] == q.desired for method, offers in guesses.items()
        }
        for label in labels:
            stats = counts[label]
            stats["total"] += 1
            stats.update(wins)
            stats["fixed"] += wins["linked"] and not wins["base"]
            stats["lost"] += wins["base"] and not wins["linked"]
    print("dominant", tag, occurrences.most_common(10))
    for group, stats in counts.items():
        print("subset", tag, group, *stats.values())


def author(corpus: Corpus, tests: Tests) -> None:
    """Omit the most prolific contributor from both seed links and raw text."""
    index = Positions(Index(ROOT / "utterances" / "others" / "index"))
    residual = [
        (i, j)
        for i, j in corpus.direct
        if corpus.rows[i].owner != "CK" and corpus.rows[j].owner != "CK"
    ]
    print("remaining", len(residual), len(index.table.starts) - 1)
    models = derive(extract(corpus.rows, residual), 2)
    for key, queries in tests.items():
        for level in (0, 2):
            choices = proposals(models, level, clean=True)
            for rule in ("signed", "count"):
                predictions = first(index, queries, choices, rule)
                hits = sum(predictions[q.span] == q.desired for q in queries)
                print("author", key, level, rule, len(queries), hits, flush=True)


def examples(
    label: str,
    train: Corpus,
    evaluation: Corpus,
    queries: list[Request],
    positions: Positions,
) -> None:
    """Reproduce the actual source IDs of the first complete derivation for each hit."""
    seeds = extract(train.rows, train.direct)
    table = derive(seeds, 2)
    linked = proposals(table, 2, clean=True)
    actual = first(positions, queries, linked, "signed")
    natural = first(
        positions, queries, proposals(derive(seeds, 2, "mass"), 2, clean=True), "signed"
    )
    output = OUT / f"{label}-new.tsv"
    with output.open("w", encoding="utf-8") as stream:
        for q in queries:
            if q.relation in seeds or actual[q.span] != q.desired:
                continue
            support = [seeds[p][0] for p in ancestors(q.relation, table)]
            groups = [train.rows[a].group for a, _ in support]
            authors = {train.rows[n].owner for pair in support for n in pair}
            target = {evaluation.rows[n].owner for n in (q.source, q.target)}
            print(
                q.source,
                q.target,
                table[q.relation].depth,
                " ".join(q.span.old),
                " ".join(q.desired),
                int(len(set(groups)) == len(groups)),
                int(authors.isdisjoint(target)),
                int(natural[q.span] == q.desired),
                *support,
                sep="\t",
                file=stream,
            )


def main() -> None:
    """Run the dose and contributor controls and save all successful new proofs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    train = load("train")
    seeds = extract(train.rows, train.direct)
    table = derive(seeds, 2)
    positions = Positions()
    evaluation = load(args.panel)
    tests = {
        "D": panel(evaluation, evaluation.direct, clean=True).queries,
        "I": panel(evaluation, evaluation.indirect, clean=True).queries,
    }
    screen = Screen(anchors(train, seeds), seeds, evaluation, positions)
    contributor: Tests = {}
    for name, queries in tests.items():
        breakdown(name, queries, screen, table)
        examples(f"{args.panel}-{name}", train, evaluation, queries, positions)
        for subset in ("ck_only", "without_ck"):
            contributor[f"{name}_{subset}"] = [
                q for q in queries if subset in screen.groups(q)
            ]
    sizes(train, tests, positions)
    author(train, contributor)


if __name__ == "__main__":
    main()
