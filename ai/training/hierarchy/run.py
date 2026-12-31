"""Restore an omitted paragraph from the positions of repeated symbols."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import chain, groupby, islice, pairwise
from operator import itemgetter
from statistics import fmean
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT, number

if TYPE_CHECKING:
    from collections.abc import Iterator

type Article = list[list[str]]
type Pair = tuple[str, str]
type Counts = list[int]
HORIZON = 5


def articles(split: str, corpus: str = "wiki") -> Iterator[tuple[str, Article]]:
    """Keep the row boundaries and document order supplied by the corpus."""
    root = ROOT / corpus
    with (
        (root / f"{split}.ids").open(encoding="utf-8") as names,
        (root / f"{split}.txt").open(encoding="utf-8") as text,
    ):
        for name, paragraphs in groupby(
            zip(names, text, strict=True), key=itemgetter(0)
        ):
            yield name.strip(), [line.casefold().split() for _, line in paragraphs]


def observe[T](rows: list[set[T]], counts: Counts) -> None:
    """Align from both ends of each window. All offsets get equal opportunities."""
    for start in range(len(rows) - len(counts)):
        end = start + len(counts)
        for d in range(1, len(counts) + 1):
            counts[d - 1] += len(rows[start] & rows[start + d])
            counts[d - 1] += len(rows[end] & rows[end - d])


def collect(queries: set[Pair]) -> tuple[Counts, Counts, set[Pair]]:
    """Build two count rows and do a separate membership check in the same scan."""
    words = [0] * HORIZON
    pairs = [0] * HORIZON
    origins = 0
    vocab: set[str] = set()
    unseen = queries.copy()
    for _, article in articles("train"):
        origins += 2 * max(0, len(article) - HORIZON)
        masses = [set(p) for p in article]
        collections = [set(pairwise(p)) for p in article]
        observe(masses, words)
        observe(collections, pairs)
        for row in masses:
            vocab.update(row)
        for compounds in collections:
            unseen.difference_update(compounds)
    novel = {(x, y) for x, y in unseen if x in vocab and y in vocab}
    print("Aligned origins", origins, "token counts", words, "pair counts", pairs)
    print("Unseen pairs with known constituents", len(novel), "of", len(queries))
    return words, pairs, novel


def placements[T](
    insert: set[T], rows: list[set[T]], counts: Counts
) -> tuple[Counts, Counts, Counts]:
    """Measure support gained and lost by inserting at every internal gap."""
    shared = [len(insert & p) for p in rows]
    steps = [a - b for a, b in pairwise(counts)]
    gains: Counts = []
    losses: Counts = []
    for gap in range(1, len(rows)):
        gain = loss = 0
        for d, step in enumerate(steps, 1):
            # At radius d, the inserted paragraph gets both sets of neighbors.
            gain += step * sum(shared[max(0, gap - d) : gap + d])
            # Previously linked pairs across the gap move from d to d + 1.
            for left in range(max(0, gap - d), min(gap, len(rows) - d)):
                loss += step * len(rows[left] & rows[left + d])
        gains.append(gain)
        losses.append(loss)
    return (
        gains,
        [-x for x in losses],
        [a - b for a, b in zip(gains, losses, strict=True)],
    )


@dataclass(frozen=True)
class Result:
    """One placement with fractional credit for indistinguishable answers."""

    article: str
    exact: float
    pair: float
    near: float
    tied: bool


def evaluate(article: str, scores: Counts, truth: int) -> Result:
    """Compare the true gap with every rival and its immediate neighbors."""
    best = max(scores)
    ties = scores.count(best)
    answer = scores[truth]
    credit = [(answer > x) + 0.5 * (answer == x) for x in scores]
    return Result(
        article,
        (answer == best) / ties,
        (sum(credit) - 0.5) / (len(scores) - 1),
        fmean(c for i, c in enumerate(credit) if abs(i - truth) == 1),
        ties > 1,
    )


def shuffled[T](name: str, items: list[T]) -> list[T]:
    """Permute whole items while preserving their multiset."""
    order = sorted(range(len(items)), key=lambda i: number(f"{name}/{i}"))
    return [items[i] for i in order]


def scramble_words(name: str, article: Article) -> list[set[str]]:
    """Redistribute an article's tokens while keeping paragraph lengths fixed."""
    tokens = iter(shuffled(f"{name}/tokens", list(chain.from_iterable(article))))
    return [set(islice(tokens, len(row))) for row in article]


def pair_trials(
    name: str, article: Article, pairs: Counts, novel: set[Pair]
) -> Iterator[tuple[str, Result]]:
    """Check whether ordered Collections carry evidence beyond token recurrence."""
    collections = [set(pairwise(p)) for p in article]
    scrambled = [
        set(pairwise(shuffled(f"{name}/{i}", p))) for i, p in enumerate(article)
    ]
    for kind, rows in (
        ("pairs", collections),
        ("novel pairs", [row & novel for row in collections]),
        ("scrambled pairs", scrambled),
    ):
        for i in range(1, len(article) - 1):
            created, _, total = placements(rows[i], rows[:i] + rows[i + 1 :], pairs)
            yield f"{kind} gains", evaluate(name, created, i - 1)
            yield f"{kind} net", evaluate(name, total, i - 1)
            if kind == "novel pairs" and any(created):
                yield "recurring new gains", evaluate(name, created, i - 1)
                yield "recurring new net", evaluate(name, total, i - 1)


def trials(
    name: str,
    article: Article,
    words: Counts,
    pairs: Counts,
    novel: set[Pair],
) -> Iterator[tuple[str, Result]]:
    """Compare position evidence on exactly the same removed paragraphs."""
    masses = [set(p) for p in article]
    scrambled = shuffled(name, masses)
    redistributed = scramble_words(name, article)
    for i in range(1, len(article) - 1):
        truth = i - 1
        rest = masses[:i] + masses[i + 1 :]
        adjacent, _, adjacent_net = placements(masses[i], rest, [1, 0])
        gains, breaks, net = placements(masses[i], rest, words)
        for method, scores in (
            ("adjacent gains", adjacent),
            ("adjacent net", adjacent_net),
            ("token gains", gains),
            ("token breaks", breaks),
            ("token net", net),
            (
                "shuffled article",
                placements(scrambled[i], scrambled[:i] + scrambled[i + 1 :], words)[2],
            ),
            (
                "same lengths",
                placements(
                    redistributed[i], redistributed[:i] + redistributed[i + 1 :], words
                )[2],
            ),
        ):
            yield method, evaluate(name, scores, truth)
        # Restrict both the true and rival gaps to a full set of neighbors.
        trim = len(words) - 2
        if len(net) > 2 * trim + 1 and trim <= truth < len(net) - trim:
            for label, scores in (("gains", gains), ("net", net)):
                yield (
                    f"interior {label}",
                    evaluate(name, scores[trim:-trim], truth - trim),
                )
    yield from pair_trials(name, article, pairs, novel)


def report(results: dict[str, list[Result]]) -> None:
    """Show per-gap scores and compare methods within articles."""
    print("Method                  N    Top ties   Exact%    Pair%    Near%")
    for label, rows in results.items():
        print(
            f"{label:<21} {len(rows):4} {sum(r.tied for r in rows):9}"
            f" {100 * fmean(r.exact for r in rows):8.2f}"
            f" {100 * fmean(r.pair for r in rows):8.2f}"
            f" {100 * fmean(r.near for r in rows):8.2f}"
        )
    deltas: dict[str, list[float]] = defaultdict(list)
    for net, gains in zip(results["token net"], results["token gains"], strict=True):
        deltas[net.article].append(net.pair - gains.pair)
    print(
        "Articles with higher average pair score after accounting for lost links",
        sum(sum(scores) > 0 for scores in deltas.values()),
        "of",
        len(deltas),
    )
    print(
        "Average change in points, equal article weights",
        f"{100 * fmean(fmean(scores) for scores in deltas.values()):.2f}",
    )


def transfer(split: str, wiki: Counts) -> None:
    """Explore transferring distances across both corpus and unit of analysis."""
    print("Brown sentence placement")
    profiles = {"wiki": wiki}
    for source in ("brown", "books"):
        row = [0] * HORIZON
        for _, document in articles("train", source):
            observe([set(sentence) for sentence in document], row)
        profiles[source] = row
    for source, row in profiles.items():
        relative = [(x - row[-1]) / (row[0] - row[-1]) for x in row]
        print(source, row, [round(v, 4) for v in relative])

    results: dict[str, list[Result]] = defaultdict(list)
    documents = 0
    for name, document in articles(split, "brown"):
        if len(document) < 4:
            continue
        documents += 1
        masses = [set(sentence) for sentence in document]
        for i in range(1, len(masses) - 1):
            rest = masses[:i] + masses[i + 1 :]
            gains, _, net = placements(masses[i], rest, profiles["brown"])
            results["token gains"].append(evaluate(name, gains, i - 1))
            results["token net"].append(evaluate(name, net, i - 1))
            for label, counts in (
                ("adjacent", [1, 0]),
                ("equal decreases", [4, 3, 2, 1, 0]),
                ("wiki", wiki),
                ("books", profiles["books"]),
            ):
                total = placements(masses[i], rest, counts)[2]
                results[label].append(evaluate(name, total, i - 1))
    print(
        "Uniform expected exact percent",
        f"{100 * documents / len(results['token net']):.2f}",
    )
    report(results)


def main() -> None:
    """Read the shared corpus and evaluate one holdout split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--transfer", action="store_true", help="Also place Brown sentences."
    )
    args = parser.parse_args()
    items = [(doc, p) for doc, p in articles(args.split) if len(p) >= 4]
    queries = {pair for _, article in items for p in article for pair in pairwise(p)}
    weights = collect(queries)
    results: dict[str, list[Result]] = defaultdict(list)
    for doc, article in items:
        for label, result in trials(doc, article, *weights):
            results[label].append(result)
    print(
        "Uniform expected exact percent",
        f"{100 * len(items) / len(results['token net']):.2f}",
    )
    report(results)
    if args.transfer:
        transfer(args.split, weights[0])


if __name__ == "__main__":
    main()
