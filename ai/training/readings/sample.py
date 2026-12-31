"""Select two pairs of identical spellings. Put each answer in a separate ledger."""

from __future__ import annotations

import argparse
import hashlib
import random
from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import split as split_page
from ai.training.readings.corpus import LINKS, OUT, RADIUS

if TYPE_CHECKING:
    from collections.abc import Iterator


def reserve(word: str) -> bool:
    """Hold the same third of folded spellings out of development in every draw."""
    return hashlib.sha256(word.casefold().encode("utf-8")).digest()[0] % 3 == 0


class Ref(NamedTuple):
    """An evaluation reference and the original local coordinates."""

    page: int
    row: int
    slot: int
    length: int
    label: int


class Use(NamedTuple):
    """Keep the six neighbors on both sides, irrespective of their content."""

    ref: Ref
    words: tuple[str, ...]

    @property
    def spelling(self) -> str:
        """The original, case-sensitive central Mass."""
        return self.words[RADIUS]


def references(split: str) -> array[int]:
    """Resolve only numeric keys appearing in this partition to exact page IDs."""
    with (LINKS / f"{split}.links.tsv").open("rb") as source:
        high = max(int(s.split(b"\t", 4)[3]) for s in source)
    ids = array("I", [0])
    targets = "dev.targets.tsv" if split == "dev" else "targets.tsv"
    with (LINKS / targets).open("rb") as f:
        while len(ids) <= high:
            key, page, status, _ = next(f).split(b"\t", 3)
            if int(key) != len(ids):
                raise ValueError("Expected contiguous destination IDs")
            ids.append(int(page) if status == b"exact" else 0)
    return ids


def windows(split: str, report: Counter[str]) -> Iterator[Use]:
    """Observe all single-token alphabetic links with exact destinations."""
    labels = references(split)
    seen: set[int] = set()
    with (
        (LINKS / f"{split}.txt").open(encoding="utf-8") as text,
        (LINKS / f"{split}.ids").open(encoding="ascii") as pages,
        (LINKS / f"{split}.links.tsv").open(encoding="ascii") as links,
    ):
        data = enumerate(zip(text, pages, strict=True))
        row, page = -1, -1
        tokens: list[str] = []
        for record in links:
            r, a, b, key = map(int, record.split("\t", 4)[:4])
            report["links"] += 1
            if b != a + 1:
                continue
            report["one"] += 1
            if not labels[key]:
                continue
            report["exact"] += 1
            while row < r:
                row, (line, p) = next(data)
                page = int(p)
                tokens = line.split()
            if row != r or not 0 <= a < len(tokens):
                raise ValueError("Link outside paragraph")
            w = tokens[a]
            if not w.isalpha() or labels[key] == page:
                continue
            report["letter"] += 1
            if a < RADIUS or b + RADIUS > len(tokens):
                continue
            report["whole"] += 1
            if split == "dev" and reserve(w):
                continue
            if page not in seen:
                if split_page(str(page)) != split:
                    raise ValueError("Unexpected split")
                seen.add(page)
            report["pool"] += 1
            yield Use(
                Ref(page, row, a, len(tokens), labels[key]),
                tuple(tokens[a - RADIUS : b + RADIUS]),
            )
    if not seen.isdisjoint(Articles("train").ids):
        raise ValueError("A source page was in training")


type Group = tuple[Use, ...]


def draw(pool: list[Use], seed: int, report: Counter[str]) -> Iterator[Group]:
    """Draw without replacement. The presentation order has a separate random stream."""
    chooser = random.Random(f"pages/{seed}")  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    display = random.Random(f"presentation/{seed}")  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    positions = list(range(len(pool)))
    chooser.shuffle(positions)
    pages: dict[str, dict[int, Use]] = defaultdict(dict)
    for i in positions:
        item = pool[i]
        pages[item.spelling].setdefault(item.ref.page, item)
    report["spellings"] = len(pages)
    report["one_per_page"] = sum(map(len, pages.values()))
    spellings = list(pages)
    chooser.shuffle(spellings)
    busy: set[int] = set()
    used: set[str] = set()
    for w in spellings:
        groups: dict[int, list[Use]] = defaultdict(list)
        for item in pages[w].values():
            groups[item.ref.label].append(item)
        report["two_labels"] += len(groups) >= 2
        available = [g for g in groups.values() if len(g) >= 2]
        if len(available) < 2:
            continue
        report["eligible"] += 1
        if w.casefold() in used:
            report["already_used"] += 1
            continue
        free = [[u for u in g if u.ref.page not in busy] for g in available]
        eligible = [g for g in free if len(g) >= 2]
        if len(eligible) < 2:
            report["source_reuse"] += 1
            continue
        four = [u for g in chooser.sample(eligible, 2) for u in chooser.sample(g, 2)]
        busy.update(u.ref.page for u in four)
        used.add(w.casefold())
        display.shuffle(four)
        report["panels"] += 1
        report["reserve"] += reserve(w)
        yield tuple(four)


def run(split: str, seeds: list[int]) -> None:
    """Keep labels and all metadata out of the windows sent to prediction."""
    OUT.mkdir(exist_ok=True, parents=True)
    counts: Counter[str] = Counter()
    pool = list(windows(split, counts))
    print(split, dict(counts))
    for seed in seeds:
        report: Counter[str] = Counter()
        with (
            (OUT / f"{split}.{seed}.text").open("w", encoding="utf-8") as words,
            (OUT / f"{split}.{seed}.keys").open("w", encoding="ascii") as keys,
        ):
            for group in draw(pool, seed, report):
                for item in group:
                    print(*item.ref, file=keys)
                    print(*item.words, file=words)
        print(split, seed, dict(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--seeds", nargs="+", type=int, default=[0])
    args = parser.parse_args()
    run(args.split, args.seeds)
