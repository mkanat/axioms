"""Identify possible exchanges of leading or trailing letters and whole occupants."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import TATOEBA, canonical, frames
from ai.training.bridges.tables import PG, Books, numbers
from ai.training.completion.index import Index
from ai.training.lexicon.opposites.screen import OUT, frequencies, permitted

if TYPE_CHECKING:
    from collections.abc import Iterator
    from collections.abc import Set as AbstractSet

MINIMUM = 20
MAXIMUM = 2_000_000
MAX_SLOT = 24
MAX_ADDITION = 4
MIN_BASE = 4

type Pair = tuple[str, str]


class Exchange(NamedTuple):
    """A longer form with one additional Collection of letters."""

    base: str
    longer: str
    side: str
    addition: str


def additions(vocabulary: AbstractSet[str]) -> Iterator[Exchange]:
    """Align each right or left edge with another Mass in the same vocabulary."""
    for word in sorted(vocabulary):
        for n in range(1, min(len(word) - MIN_BASE, MAX_ADDITION) + 1):
            if word[n:] in vocabulary:
                yield Exchange(word[n:], word, "initial", word[:n])
            if word[:-n] in vocabulary:
                yield Exchange(word[:-n], word, "final", word[-n:])


class Evidence(NamedTuple):
    """Positions shared within original utterances."""

    shared: Counter[Pair]
    narrow: Counter[Pair]
    total: Counter[str]


def slots(vocabulary: AbstractSet[str]) -> Evidence:
    """Keep every two through twenty-four way exchange in the short utterances."""
    shared: Counter[Pair] = Counter()
    narrow: Counter[Pair] = Counter()
    total: Counter[str] = Counter()
    for _, _, words in frames():
        if not 2 <= len(words) <= MAX_SLOT:
            continue
        valid = tuple(w for w in canonical(words) if w in vocabulary)
        if len(valid) < 2:
            continue
        shared.update(combinations(valid, 2))
        total.update(valid)
        if len(words) == 2:
            narrow[(valid[0], valid[1])] += 1
    return Evidence(shared, narrow, total)


def prepare() -> None:
    """Record alphabetic Masses and eligible pairs without any reference information."""
    OUT.mkdir(exist_ok=True, parents=True)
    index = Index(PG / "index")
    whole = Books.find(index)
    numbers(OUT / "starts", whole.starts)
    counts = frequencies(index, whole)
    numbers(OUT / "keep", map(int, permitted(whole.ids)))
    print("books", len(whole.ids), flush=True)
    vocab = {
        w
        for w, i in index.ids.items()
        if len(w) >= 3
        and w.isascii()
        and w.isalpha()
        and MINIMUM <= counts[i] <= MAXIMUM
    }
    print("eligible Masses", len(vocab), flush=True)
    pairs: set[Pair] = set()
    signs: Counter[str] = Counter()
    with (OUT / "letters").open("w", encoding="utf-8") as f:
        for e in additions(vocab):
            print(*e, file=f)
            a, b = sorted((e.base, e.longer))
            pairs.add((a, b))
            signs[e.side] += 1
    print("letter pairs", len(pairs), signs, flush=True)
    usage = slots(vocab)
    with (OUT / "slots").open("w", encoding="utf-8") as f:
        for p, n in sorted(usage.shared.items()):
            print(*p, n, usage.narrow[p], file=f)
            pairs.add(p)
    print("pairs from utterances", len(usage.shared), len(usage.total), flush=True)
    a = Index(TATOEBA / "index")
    keep = {w for p in pairs for w in p}
    with (OUT / "words").open("w", encoding="utf-8") as f:
        for w in sorted(keep):
            code = index.ids[w]
            print(
                w,
                code,
                counts[code],
                a.frequency(a.ids.get(w, 0)),
                usage.total[w],
                file=f,
            )
    print("all pairs", len(pairs), len(keep), flush=True)
    with (OUT / "pairs").open("w", encoding="utf-8") as f:
        for x, y in sorted(pairs):
            print(index.ids[x], index.ids[y], file=f)


if __name__ == "__main__":
    prepare()
