"""Match already answered omissions using only the original supplied rows and labels."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.order.delete.prepare import DIRECTORY
from ai.training.descriptions.order.delete.score import cases
from ai.training.descriptions.order.delete.write import METHODS, STUDIES
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.write import data

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Link = tuple[int, int]


class Reference(NamedTuple):
    """Positions here are the original article ordinals, never shown to the writers."""

    ordinal: int
    word: str
    paragraph: str


class Written(NamedTuple):
    """The sealed choices and whether the correct multiset gave the right order."""

    known: tuple[str, ...]
    hidden: str
    observed: bool
    order: bool
    selected: dict[str, str]


def choose(
    group: list[Reference], *, both: bool = False, unique: bool = False
) -> Link | None:
    """Use the earliest second page, resolving ties by earliest first page."""
    spellings = {item.word for item in group}
    if len(spellings) < 2:
        return None
    if not both:
        first = group[0]
        second = next(y for y in group if y.word != first.word)
        return first.ordinal, second.ordinal
    # A stored pair (X,Y) identifies the first article missing X and showing
    # both X and Y in prose. The opposite pair supplies an eligible contrast.
    earliest: dict[tuple[str, str], int] = {}
    for item in group:
        counts = Counter(item.paragraph.split())
        visible = {
            t for t, n in counts.items() if (not unique or n == 1) and t in spellings
        }
        w = item.word
        if w not in visible:
            continue
        visible.remove(w)
        earlier = [earliest[(t, w)] for t in visible if (t, w) in earliest]
        if earlier:
            return min(earlier), item.ordinal
        for t in visible:
            earliest.setdefault((w, t), item.ordinal)
    return None


def select(folder: Path, split: str) -> tuple[int, int, dict[str, list[Link]]]:
    """Complete all matching before consulting any outputs."""
    groups: dict[str, list[Reference]] = defaultdict(list)
    pages = 0
    with (
        (folder / f"{split}.asks").open(encoding="utf-8") as prompts,
        (folder / f"{split}.gold").open(encoding="utf-8") as labels,
    ):
        for prompt, label in zip(prompts, labels, strict=True):
            supplied, paragraph = prompt.rstrip("\n").split("\t")
            raw, word, full = label.rstrip("\n").split("\t")
            tokens = full.split()
            if sorted([*supplied.split(), word]) != sorted(tokens):
                raise ValueError("Unmatched supplied words")
            if len(set(tokens)) != len(tokens):
                continue
            groups[supplied].append(Reference(int(raw), word, paragraph))
            pages += 1
    settings: dict[str, list[Link]] = {"any": [], "both": [], "once": []}
    for group in groups.values():
        for key, contrasts in settings.items():
            pair = choose(group, both=key != "any", unique=key == "once")
            if pair:
                contrasts.append(pair)
    return pages, len(groups), settings


def retrieve(
    study: str, needed: set[int], folder: Path, original: Path
) -> dict[int, Written]:
    """Visit the same validated responses as the main omission scorer."""
    result: dict[int, Written] = {}
    for x in cases(study, folder, original):
        if x.prior.ordinal in needed:
            result[x.prior.ordinal] = Written(
                x.given.known,
                x.word,
                bool(x.given.observations),
                x.prior.winners["joint"][0] == x.prior.truth,
                {method: output.word for method, output in x.given.choices.items()},
            )
    if set(result) != needed:
        raise ValueError("Missing replies")
    return result


HEADER = (
    "words_both",
    "words_one",
    "words_neither",
    "orders_both",
    "orders_one",
    "orders_neither",
    "favor_recorded",
    "favor_swap",
    "equal",
)


def assess(a: Written, b: Written, method: str, *, both: bool) -> tuple[int, ...]:
    """Score both assignments of the two omitted Masses and the original orders."""
    if a.known != b.known or a.observed != b.observed or a.hidden == b.hidden:
        raise ValueError("Bad contrast")
    u, v = a.selected[method], b.selected[method]
    correct = int(u == a.hidden) + int(v == b.hidden)
    ordered = int(u == a.hidden and a.order) + int(v == b.hidden and b.order)
    swapped = int(u == b.hidden) + int(v == a.hidden)
    if method == "literal" and u != v:
        raise ValueError("Literal choice used more than the supplied multiset")
    if both and method in {"presence", "inside"} and correct == 2:
        raise ValueError("Literal presence choices violated their fixed ordering")
    return (
        int(correct == 2),
        int(correct == 1),
        int(not correct),
        int(ordered == 2),
        int(ordered == 1),
        int(not ordered),
        int(correct > swapped),
        int(correct < swapped),
        int(correct == swapped),
    )


def rows(
    key: str, paired: list[tuple[Written, Written]]
) -> Iterator[tuple[str | int, ...]]:
    """Keep an explicit zero numerator for rules with no correct choice."""
    for suffix in ("", "_absent"):
        use = [(a, b) for a, b in paired if not suffix or not a.observed]
        for method in METHODS:
            sums = [0] * len(HEADER)
            for a, b in use:
                values = assess(a, b, method, both=key != "any")
                for i, value in enumerate(values):
                    sums[i] += value
            yield (key + suffix, method, len(use), *sums)


def measure(study: str, folder: Path = DIRECTORY, original: Path = WORK) -> None:
    """Compute each diagnostic once without retraining or changing any reply."""
    n, m, selection = select(folder, data(study))
    needed = {i for links in selection.values() for pair in links for i in pair}
    results = retrieve(study, needed, folder, original)
    print(n, "eligible pages", m, "supplied multisets")
    with (folder / f"{study}.pairs.tsv").open("w", encoding="utf-8") as output:
        print("group", "method", "pairs", *HEADER, sep="\t", file=output)
        for key, links in selection.items():
            print(key, len(links), "matched")
            for row in rows(key, [(results[i], results[j]) for i, j in links]):
                print(*row, sep="\t", file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    measure(parser.parse_args().study)
