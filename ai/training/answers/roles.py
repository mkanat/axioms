"""Compare possible answer Collections by positions in other English utterances."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.discover import (
    CORPUS,
    END,
    START,
    X,
    fold,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.answers.discover import (
        Example,
        Exchange,
        Frame,
        Words,
    )
    from ai.training.completion.index import Index

type Codes = tuple[int, ...]
type Contexts = set[tuple[int, int]]
WIDTH = 4
CONTROLS = 5


def occurrences(index: Index, phrase: Codes) -> Iterator[int]:
    """All beginnings of a Collection in observed rows."""
    if not phrase:
        return
    n = min(len(phrase), 3)
    for p in index.witnesses(phrase, n):
        start = p - len(phrase) + 1
        if start >= 0 and all(
            index.text[start + i] == v for i, v in enumerate(phrase[:-n])
        ):
            yield start


def omit_dialogues(index: Index, rows: Sequence[Exchange]) -> set[int]:
    """Set aside every position in an observed exchange."""
    return {p for _, _, i in rows for p in range(index.starts[i], index.starts[i + 1])}


def contexts(index: Index, phrase: Codes, skip: set[int]) -> Contexts:
    """Keep distinct joint observations of both immediate neighbors."""
    return {
        (index.text[p - 1], index.text[p + len(phrase)])
        for p in occurrences(index, phrase)
        if p not in skip
    }


def fills(line: Words, neighbors: tuple[str, str]) -> Iterator[Words]:
    """Observe possible fillers. An adjacent X requires a visible word."""
    left, right = neighbors
    w = (START, *fold(line), END)
    for i in range(len(line)):
        if w[i] != left and not (left == X and i and w[i][0].isalpha()):
            continue
        for j in range(i + 1, min(i + WIDTH, len(line)) + 1):
            if not line[j - 1][0].isalpha():
                break
            if w[j + 1] == right or (
                right == X and j < len(line) and w[j + 1][0].isalpha()
            ):
                yield line[i:j]


class Offer(NamedTuple):
    """An observed spelling, its number of witnesses and proposed role comparisons."""

    words: Words
    witnesses: int
    size: int
    shared: tuple[int, ...]
    normal: float
    reflected: float
    displaced: tuple[float, ...]


class Table(NamedTuple):
    """Use only Tatoeba for the possible final words and their positions."""

    options: dict[Words, Offer]
    origins: list[Words]
    shifts: list[list[Words]]


def vocabulary(frame: Frame, rows: Sequence[Exchange]) -> dict[Words, Counter[Words]]:
    """Count literal surface forms separately."""
    excluded = {item.row for item in rows}
    names: dict[Words, Counter[Words]] = defaultdict(Counter)
    neighbors = frame.neighbors()
    left, right = neighbors
    fixed = {START, END, X}
    with (CORPUS / "train.txt").open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            if i in excluded:
                continue
            text = line.casefold()
            if (left not in fixed and left not in text) or (
                right not in fixed and right not in text
            ):
                continue
            for seen in fills(tuple(line.split()), neighbors):
                names[fold(seen)][seen] += 1
    return names


def single_words(rows: Sequence[Exchange]) -> dict[Words, Counter[Words]]:
    """Admit every alphabetic word, regardless of its position in the answer."""
    excluded = {item.row for item in rows}
    words: Counter[str] = Counter()
    with (CORPUS / "train.txt").open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            if i not in excluded:
                words.update(line.split())
    names: dict[Words, Counter[Words]] = defaultdict(Counter)
    for word, count in words.items():
        if word[0].isalpha():
            names[(word.casefold(),)][(word,)] += count
    return names


def shifts(
    index: Index, originals: list[Words], spellings: dict[Words, Words]
) -> list[list[Words]]:
    """Five different replacements matched on observed frequency and initial case."""
    result: list[list[Words]] = [[] for _ in range(CONTROLS)]
    taken = set(originals)

    def count(key: Words) -> int:
        return index.frequency(index.ids[key[0]])

    for key in originals:
        upper = spellings[key][0][0].isupper()
        choices = [
            word
            for word, text in spellings.items()
            if len(word) == 1 and word not in taken and text[0][0].isupper() == upper
        ]
        target = count(key)
        choices.sort(key=lambda t: (abs(count(t) - target), t))
        for group, word in zip(result, choices[:CONTROLS], strict=True):
            group.append(word)
            taken.add(word)
    return result


def agreement(own: Contexts, others: list[Contexts]) -> tuple[tuple[int, ...], float]:
    """Return overlaps and the least shared fraction of the two sets' union."""
    overlaps = tuple(len(own & other) for other in others)
    score = min(
        same / max(len(own) + len(other) - same, 1)
        for same, other in zip(overlaps, others, strict=True)
    )
    return overlaps, score


def table(
    index: Index,
    rows: Sequence[Exchange],
    frame: Frame,
    examples: list[Example],
    *,
    wide: bool = False,
) -> Table:
    """Learn evidence of a common role independently of the given question."""
    names = single_words(rows) if wide else vocabulary(frame, rows)
    spellings = {key: count.most_common(1)[0][0] for key, count in names.items()}
    origins: list[Words] = list(
        dict.fromkeys((item.new.casefold(),) for item in examples)
    )
    for key in origins:
        spellings.setdefault(key, key)
    moved = shifts(index, origins, spellings)
    skip = omit_dialogues(index, rows)
    edge = tuple(index.encode(frame.neighbors()))

    def positions(key: Words) -> Contexts:
        result = contexts(index, tuple(index.encode(key)), skip)
        # Do not count the frame all eligible words can already occupy.
        if wide:
            return {(a, b) for a, b in result if a != edge[0] and b != edge[1]}
        result.discard((edge[0], edge[1]))
        return result

    actual = [positions(k) for k in origins]
    mirror = [{(b, a) for a, b in group} for group in actual]
    alternatives = [[positions(k) for k in group] for group in moved]
    options = {}
    for key, count in names.items():
        own = positions(key)
        shared, normal = agreement(own, actual)
        options[key] = Offer(
            spellings[key],
            count.total(),
            len(own),
            shared,
            normal,
            agreement(own, mirror)[1],
            tuple(agreement(own, group)[1] for group in alternatives),
        )
    return Table(options, origins, moved)
