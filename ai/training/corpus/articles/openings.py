"""Extend the fixed four-word comparison to every observed alphabetic spelling."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus import encyclopedia
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.jumped import ORIGINS
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def locations(t: Index, delta: int, origin: str) -> Iterator[int]:
    """Read the column at the displacement required by the unfinished row."""
    for p in t.witnesses(t.encode([origin]), 1):
        q = p - delta
        if (
            2 <= q < len(t.text)
            and t.text[q]
            and all(t.text[min(p, q) + 1 : max(p, q)])
        ):
            yield q


def distant(t: Index, word: str, positions: list[set[str]]) -> None:
    """Check the frequent Masses from the less frequent candidate side."""
    x = t.ids.get(word)
    if x is None:
        return
    the, period = t.encode(["the", "."])
    if word not in positions[1] and t.witnesses([the, x], 2):
        positions[1].add(word)
    posts = t.witnesses([x], 1)
    if word not in positions[2] and any(
        t.text[p + 1] and t.text[p + 2] == period for p in posts
    ):
        positions[2].add(word)
    if word not in positions[6] and any(
        p >= 7 and t.text[p - 5] == the and all(t.text[p - 4 : p]) for p in posts
    ):
        positions[6].add(word)


def simultaneous(t: Index) -> dict[int, Counter[str]]:
    """Require a single occurrence around which each additional position fits."""
    required = [(i, t.ids.get(w, -1)) for i, w in ORIGINS]
    result: dict[int, Counter[str]] = defaultdict(Counter)
    for p in locations(t, *ORIGINS[0]):
        w = t.words[t.text[p]]
        if not w.isalpha():
            continue
        row = t.row(p)
        a, b = t.starts[row : row + 2]
        for k, (d, x) in enumerate(required, 1):
            if not a <= p + d < b or t.text[p + d] != x:
                break
            result[k][w] += 1
    return result


def compare(paths: list[Path]) -> None:
    """Combine all signed columns by spelling, retaining both denominators."""
    together: dict[int, Counter[str]] = defaultdict(Counter)
    independent: list[set[str]] = [set() for _ in ORIGINS]
    for path in paths:
        t = Index(path)
        for n, row in simultaneous(t).items():
            together[n].update(row)
        for h in (3, 4, 5):
            independent[h].update(t.words[t.text[i]] for i in locations(t, *ORIGINS[h]))
        del t
    independent[0].update(together[1])
    for path in paths:
        t = Index(path)
        for word in independent[0]:
            distant(t, word, independent)
        del t
    for n in range(1, len(ORIGINS) + 1):
        shared = set.intersection(*independent[:n])
        rows = together[n]
        if not rows.keys() <= shared:
            raise ValueError(
                "A common witness did not agree with all individual origins"
            )
        print(
            n,
            "separate",
            len(shared),
            "together",
            len(rows),
            "witnesses",
            rows.total(),
            rows.most_common(5),
            flush=True,
        )


def groups(before: list[str], whole: list[str]) -> Iterator[str]:
    """Allow one witness in each context that contains the corresponding word."""
    for x in ("horse", "cow"):
        for k, found in (
            ("page", x in whole),
            ("earlier", x in before),
            ("adjacent", before[-1:] == [x]),
            ("with the", before[-2:] == ["the", x]),
        ):
            if found:
                yield x + " " + k


def contexts() -> None:
    """Vary how closely horse or cow must precede the three observed Masses."""
    pages = Articles("train")
    words: dict[str, Counter[str]] = defaultdict(Counter)
    articles: dict[str, set[str]] = defaultdict(set)
    for part in shards():
        t = Index(part.directory)
        for p in t.witnesses(t.encode(["jumped", "over", "the"]), 3):
            w = t.words[t.text[p + 1]]
            row = t.row(p)
            number = part.global_row(row)
            page = pages.by_row(number)
            text = pages.paragraphs(page)
            before = (
                text[number - page.first].casefold().split()[: p - t.starts[row] - 2]
            )
            whole = " ".join(text).casefold().split()
            for name in groups(before, whole):
                words[name][w] += 1
                articles[name].add(page.page)
                if name == "horse adjacent":
                    print("horse", page.page, number, w)
            articles["all"].add(page.page)
            if w == "moon":
                articles["moon"].add(page.page)
        del t
    print("distinct articles", len(articles["all"]), "moon", len(articles["moon"]))
    for label, c in sorted(words.items()):
        print(
            label, c.total(), len(articles[label]), "moon", c["moon"], c.most_common(6)
        )


if __name__ == "__main__":
    compare([encyclopedia.DEST / "index"])
    compare([s.directory for s in shards()])
    contexts()
