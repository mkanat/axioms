"""Align repeated decimal spellings with both ends of a sequence of years."""

from __future__ import annotations

import json
from bisect import bisect_right
from collections import Counter
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.learn import OUT, STOP, sample
from ai.training.paragraph_facts.transfer.discover import skip

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

FOLDER = OUT / "career"
RULES = FOLDER / "positions.json"
OUTPUT = FOLDER / "predictions.jsonl"
TOPIC = "Major League Baseball"
PROMPTS = (
    f"The {TOPIC} debut of {{}} was in",
    f"The final {TOPIC} game of {{}} was in",
)
A, B = (set(tokenize(p.format("")).casefold().split()) for p in PROMPTS)
CUES = A ^ B
type Pair = tuple[str, str]
type Mentions = dict[str, set[str]]
type Record = tuple[list[str], Mentions]


def year(w: str) -> bool:
    """Supply the requested shape, with no list of spellings or numeric ordering."""
    return len(w) == 4 and w.isdecimal()


def nearby(rows: Sequence[str]) -> Iterator[tuple[str, int, str]]:
    """Visit later decimal spellings near each distinct cue on either side."""
    for row in rows:
        words = row.casefold().split()
        for j, word in enumerate(words):
            if word not in CUES:
                continue
            for step in (-1, 1):
                for k in range(1, 13):
                    i = j + step * k
                    if i < 0 or i >= len(words) or words[i] in STOP:
                        break
                    if year(words[i]):
                        yield word, step * k, words[i]


def origins(words: list[str]) -> Iterator[tuple[str, Pair]]:
    """Observe the two outer decimal positions after the first visit to each Mass."""
    places = [i for i, w in enumerate(words) if year(w)]
    if len(places) < 2:
        return
    last = words[places[-1]]
    seen: set[str] = set()
    for i, word in enumerate(words[: places[-2]]):
        if word in seen or word.isdecimal():
            continue
        seen.add(word)
        first = words[places[bisect_right(places, i)]]
        if first != last:
            yield word, (first, last)


class Alignment(NamedTuple):
    """Two cues, a common origin and page counts for each cue and position."""

    cues: Pair
    word: str
    left: tuple[int, int]
    right: tuple[int, int]

    def product(self) -> int:
        """Reward opposite preferences that both have wide support."""
        a, b = self.left
        c, d = self.right
        return (a - b) * (d - c)

    def reverse(self) -> bool:
        """Check whether the first request takes the last position."""
        return self.left[1] > self.left[0]


def align(records: list[Record], shift: int = 0) -> list[Alignment]:
    """Rotate the later observations for a comparison preserving their counts."""
    counts: Counter[tuple[str, str, int]] = Counter()
    for i, (words, _) in enumerate(records):
        mentions = records[(i + shift) % len(records)][1]
        for word, ends in origins(words):
            for cue, found in mentions.items():
                for side, value in enumerate(ends):
                    if value in found:
                        counts[(word, cue, side)] += 1
    choices = []
    for word in sorted({w for w, _, _ in counts}):
        for a, b in product(sorted(A - B), sorted(B - A)):
            x, y = counts[(word, a, 0)], counts[(word, a, 1)]
            u, v = counts[(word, b, 0)], counts[(word, b, 1)]
            item = Alignment((a, b), word, (x, y), (u, v))
            if item.product() > 0:
                choices.append(item)
    return sorted(choices, key=Alignment.product, reverse=True)


def supported(item: Alignment) -> bool:
    """Require an excess of fifty distinct pages for each request."""
    return all(abs(a - b) >= 50 for a, b in (item.left, item.right))


def intervals(records: list[Record], best: Alignment) -> list[tuple[Pair, int, int]]:
    """Realign on two occupants separated by a single token after the top origin."""
    direct: Counter[Pair] = Counter()
    crossed: Counter[Pair] = Counter()
    a, b = best.cues[::-1] if best.reverse() else best.cues
    for words, found in records:
        if best.word not in words:
            continue
        tail = words[words.index(best.word) :]
        places = [i for i, w in enumerate(tail) if year(w)]
        if len(places) != 2 or places[1] != places[0] + 2:
            continue
        i, j = places
        x, y = tail[i], tail[j]
        if x == y:
            continue
        pair = tail[i - 1], tail[j - 1]
        if x in found[a] or y in found[b]:
            direct[pair] += 1
        if x in found[b] or y in found[a]:
            crossed[pair] += 1
    return [
        (pair, n, crossed[pair])
        for pair, n in direct.most_common()
        if n - crossed[pair] >= 10
    ]


def discover() -> None:
    """Keep the prompt topic in the lead. Withhold all supplied names by heading."""
    topic = f" {TOPIC.casefold()} "
    records: list[Record] = []
    n = 0
    for rows in sample(Articles("train"), skip(), 1):
        n += 1
        lead = rows[0].casefold()
        if topic not in f" {lead} ":
            continue
        found = {cue: set[str]() for cue in CUES}
        for cue, _, value in nearby(rows[1:]):
            found[cue].add(value)
        records.append((lead.split(), found))
    choices = [item for item in align(records) if supported(item)]
    best = choices[0]
    same = [x for x in choices if x.cues == best.cues and x.reverse() == best.reverse()]
    shifted = align(records, 1)
    table = {
        "pages": [n, len(records)],
        "origins": same,
        "intervals": intervals(records, best),
        "shifted": shifted[:1],
        "shifted_supported": sum(map(supported, shifted)),
    }
    print(table)
    FOLDER.mkdir(parents=True, exist_ok=True)
    RULES.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    discover()
