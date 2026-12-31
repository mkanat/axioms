"""Choose one new order, with no indicated position or list of alternatives."""

from __future__ import annotations

import argparse
import random
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.demonstrated.alignment import OUT, changed, load
from ai.training.demonstrated.motion import (
    WIDTH,
    Move,
    allowed,
    demonstrated,
    english,
    moves,
    unlinked,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.completion.index import Index
    from ai.training.demonstrated.alignment import Corpus, IDs, Pair, Text


class Action(NamedTuple):
    """One proposal, its new word order and its three new signed adjacencies."""

    move: Move
    result: Text
    column: tuple[tuple[str, str], ...]


def actions(row: Text) -> Iterator[Action]:
    """Try each location and width in order, first moving the left word right."""
    for i in range(len(row)):
        left = row[i - 1] if i else ""
        for j in range(i + 1, min(len(row), i + WIDTH + 1)):
            right = row[j + 1] if j + 1 < len(row) else ""
            for forward in (True, False):
                mass = row[i] if forward else row[j]
                over = row[i + 1 : j + 1] if forward else row[i:j]
                if not allowed(mass, over):
                    continue
                a, b = (over, (mass,)) if forward else ((mass,), over)
                yield Action(
                    Move(left, mass, over, right),
                    row[:i] + a + b + row[j + 1 :],
                    ((left, a[0]), (a[-1], b[0]), (b[-1], right)),
                )


class Adjacent:
    """Check whether each ordered neighbor pair occurred in the training rows."""

    def __init__(self, index: Index) -> None:
        """Remember whether words occurred at either boundary."""
        self.index = index
        self.answers: dict[tuple[str, str], bool] = {}
        self.start = {index.text[p] for p in index.starts[:-1]}
        self.end = {index.text[p - 2] for p in index.starts[1:]}

    def seen(self, pair: tuple[str, str]) -> bool:
        """Count an absent word as failing a position."""
        if pair not in self.answers:
            self.answers[pair] = self._observed(pair)
        return self.answers[pair]

    def _observed(self, pair: tuple[str, str]) -> bool:
        left, right = self.index.encode(pair)
        if not left:
            return right in self.start
        if not right:
            return left in self.end
        return bool(self.index.witnesses([left, right], 2))


type Columns = tuple[str, str, int, str, str]


def columns(m: Move) -> Columns:
    """Align on the moving word and on the two ends of the crossed Collection."""
    return m.left, m.over[0], len(m.over), m.over[-1], m.right


class Inventory:
    """Retain one observation for each attested set of signed positions."""

    def __init__(self, observations: Iterable[Move]) -> None:
        """Keep the number of different Collections crossed, independently of repeats."""
        self.aligned: dict[tuple[str, Columns], tuple[int, int]] = {}
        self.contacts: dict[str, set[Text]] = defaultdict(set)
        self.patterns: dict[str, set[Columns]] = defaultdict(set)
        for m in observations:
            self.contacts[m.mass].add(m.over)
            self.patterns[m.mass].add(columns(m))

    def agreement(self, mass: str, view: Columns) -> tuple[int, int]:
        """Count matching positions against each known placement of this word."""
        if (mass, view) in self.aligned:
            return self.aligned[(mass, view)]
        found = times = 0
        left, first, width, last, right = view
        for a, b, c, d, e in self.patterns[mass]:
            value = (
                (left == a) + (first == b) + (width == c) + (last == d) + (right == e)
            )
            if value > found:
                found, times = value, 1
            elif value == found:
                times += 1
        self.aligned[(mass, view)] = found, times
        return found, times

    def rules(
        self, move: Move, witnessed: int
    ) -> Iterator[tuple[str, tuple[int, ...]]]:
        """Compare copying, distinct observations, signed alignment and their union."""
        yield "edges", (witnessed,)
        if move.mass not in self.contacts:
            return
        seen = self.contacts[move.mass]
        total = len(seen)
        same = int(move.over in seen)
        if same:
            yield "copy", (witnessed, total)
        yield "count", (total,)
        yield "count_edges", (witnessed, total)
        key = columns(move)
        observed = self.agreement(move.mass, key)
        backwards = self.agreement(move.mass, (key[4], key[3], key[2], key[1], key[0]))
        yield "origins", (same, *observed, total)
        yield "reverse_origins", (same, *backwards, total)
        frame = self.agreement(move.mass, (key[0], "", 0, "", key[4]))
        inside = self.agreement(move.mass, ("\0", key[1], key[2], key[3], "\0"))
        yield "frame", (same, *frame, total)
        yield "inside", (same, *inside, total)
        yield "signed", (same, witnessed, *observed, total)
        yield "reverse", (same, witnessed, *backwards, total)


def choose(row: Text, inventory: Inventory, adjacent: Adjacent) -> dict[str, Action]:
    """Construct all proposals from the supplied Masses alone."""
    best: dict[str, tuple[int, ...]] = {}
    winners = {}
    for action in actions(row):
        count = sum(map(adjacent.seen, action.column))
        for rule, key in inventory.rules(action.move, count):
            if key > best.get(rule, ()):
                best[rule] = key
                winners[rule] = action
    return winners


class Panel(NamedTuple):
    """One target may have more than one explanation of a movement."""

    corpus: Corpus
    all_sources: int
    alternatives: dict[int, dict[int, set[Move]]]


def questions(corpus: Corpus, labels: Iterable[IDs]) -> Panel:
    """Ask for a new order on every source with a reachable reference."""
    population = set()
    options: dict[int, dict[int, set[Move]]] = defaultdict(dict)
    for i, j in labels:
        a, b = corpus.rows[i], corpus.rows[j]
        if not changed(a, b):
            continue
        population.update((i, j))
        answers = set(moves(a.text, b.text))
        if answers:
            options[i][j] = answers
            options[j][i] = answers
    return Panel(corpus, len(population), dict(options))


def subsets(
    panel: Panel, observations: set[Move], dominant: set[str]
) -> dict[str, set[int]]:
    """Require every reachable option of a source to be new."""
    known = {m.relation() for m in observations}
    origins = {(m.mass, m.left, m.right) for m in observations}
    classes: dict[str, set[int]] = defaultdict(set)
    for uid, references in panel.alternatives.items():
        classes["all"].add(uid)
        valid = set().union(*references.values())
        owners = {panel.corpus.rows[u].owner for u in [uid, *references]}
        if "CK" not in owners:
            classes["others"].add(uid)
        if all(m.relation() not in known for m in valid):
            classes["new"].add(uid)
            if all(m.mass not in dominant for m in valid):
                classes["new_tail"].add(uid)
            if "CK" not in owners:
                classes["new_others"].add(uid)
            if all(len(m.over) > 1 for m in valid):
                classes["new_long"].add(uid)
            if all((m.mass, m.left, m.right) not in origins for m in valid):
                classes["new_frame"].add(uid)
    return dict(classes)


class Count(NamedTuple):
    """Score one attempt per source ID. Abstention counts as a miss."""

    right: int
    offered: int
    types: int
    dominant: int
    groups: float


def score(
    panel: Panel, ids: set[int], results: dict[int, dict[str, Action]], rule: str
) -> Count:
    """Count recovered changes once per source, then average over whole components."""
    attempted = 0
    types: Counter[Pair] = Counter()
    counts: Counter[int] = Counter()
    good: Counter[int] = Counter()
    for i in sorted(ids):
        group = panel.corpus.rows[i].group
        counts[group] += 1
        if rule not in results[i]:
            continue
        attempted += 1
        best = results[i][rule]
        if any(best.result == panel.corpus.rows[j].text for j in panel.alternatives[i]):
            types[best.move.relation()] += 1
            good[group] += 1
    rate = sum(good[g] / count for g, count in counts.items()) / len(counts)
    return Count(
        good.total(), attempted, len(types), max(types.values(), default=0), rate * 100
    )


class Evidence(NamedTuple):
    """Keep observations and their contributor screen together."""

    sources: dict[str, set[Move]]
    index: Index
    exclude: bool


def run(
    label: str,
    test: Panel,
    screens: dict[str, set[int]],
    evidence: Evidence,
) -> None:
    """Score identical prompts and controls with direct and unlinked observations."""
    sources, index, exclude = evidence
    adjacent = Adjacent(index)
    print("rows", label, test.all_sources, "exclude", exclude, flush=True)
    for name, training in sources.items():
        inventory = Inventory(training)
        actions_by_source = {
            uid: choose(test.corpus.rows[uid].text, inventory, adjacent)
            for uid in test.alternatives
        }
        rules = (
            ("signed", "origins")
            if exclude or name.startswith(("draw", "sample"))
            else (
                "edges",
                "copy",
                "count",
                "count_edges",
                "origins",
                "reverse_origins",
                "frame",
                "inside",
                "signed",
                "reverse",
            )
        )
        for group, ids in screens.items():
            for rule in rules:
                if exclude and group not in {"others", "new_others"}:
                    continue
                result = score(test, ids, actions_by_source, rule)
                print(
                    "drop" if exclude else "score",
                    label,
                    name,
                    group,
                    rule,
                    len(ids),
                    *result[:-1],
                    f"{result.groups:.2f}",
                )
        if not exclude and name in {"linked", "text"}:
            for rule in ("origins", "signed"):
                save(
                    f"{label}-{name}",
                    test,
                    actions_by_source,
                    rule,
                    screens.get("new", set()),
                )


def save(
    label: str,
    panel: Panel,
    outputs: dict[int, dict[str, Action]],
    rule: str,
    new: set[int],
) -> None:
    """Record every chosen movement and its source and reference IDs for inspection."""
    with (OUT / f"{label}-{rule}-moves.tsv").open("w", encoding="utf-8") as stream:
        for uid, predictions in outputs.items():
            if rule not in predictions:
                continue
            attempt = predictions[rule]
            refs = panel.alternatives[uid]
            correct = any(attempt.result == panel.corpus.rows[j].text for j in refs)
            print(
                uid,
                ",".join(map(str, refs)),
                int(uid in new),
                int(correct),
                attempt.move.mass,
                " ".join(attempt.move.over),
                " ".join(attempt.result),
                sep="\t",
                file=stream,
            )


def controls(
    examples: set[Move], english_rows: set[Move]
) -> Iterator[tuple[str, set[Move]]]:
    """Match the observed movers and the number of observations per mover."""
    sizes = Counter(m.mass for m in examples)
    eligible: dict[str, list[Move]] = defaultdict(list)
    for m in sorted(english_rows):
        if m.mass in sizes:
            eligible[m.mass].append(m)
    yield "same_words", {m for values in eligible.values() for m in values}
    for seed in range(5):
        gen = random.Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] -- Reproducible controls.
        yield (
            f"draw{seed}",
            {m for k, values in eligible.items() for m in gen.sample(values, sizes[k])},
        )


def samples(train: Corpus) -> Iterator[tuple[str, set[Move]]]:
    """Use the same nested draws of direct links as for lexical exchanges."""
    for seed in range(5):
        links = train.direct.copy()
        random.Random(seed).shuffle(links)  # ruff: ignore[suspicious-non-cryptographic-random-usage] -- Reproducible controls.
        for size in (100, 1000, 10000, 50000):
            yield f"sample{size}_{seed}", demonstrated(train, links[:size])


def main() -> None:
    """Compare both origins of training evidence on the same held-out panels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    args = parser.parse_args()
    train = load("train")
    evaluation = load(args.panel)
    screens: dict[str, dict[str, set[int]]] = {}
    for flag in (False, True):
        index = english(exclude=flag)
        links = [
            pair
            for pair in train.direct
            if not flag or all(train.rows[i].owner != "CK" for i in pair)
        ]
        seeded = demonstrated(train, links)
        text = unlinked(index, exclude=flag, build=False)
        if seeded - text:
            raise ValueError("The unlinked corpus should include every supplied motion")
        sources = {"linked": seeded, "text": text}
        if not flag:
            sources.update(controls(seeded, text))
            sources.update(samples(train))
        for name, source in sources.items():
            print(
                "training",
                flag,
                name,
                len(source),
                len({i.mass for i in source}),
                len({i.relation() for i in source}),
                flush=True,
            )
        for code, tests in (("D", evaluation.direct), ("I", evaluation.indirect)):
            label = f"{args.panel}-{code}"
            panel = questions(evaluation, tests)
            if not flag:
                heavy = Counter(m.mass for m in sorted(seeded)).most_common(3)
                screens[label] = subsets(panel, text, {mass for mass, _ in heavy})
            run(label, panel, screens[label], Evidence(sources, index, flag))


if __name__ == "__main__":
    main()
