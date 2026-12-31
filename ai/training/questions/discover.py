"""Find changes near Start when the closing Collection stays and End changes."""

from __future__ import annotations

import argparse
import random
import sys
from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import DEST
from ai.training.questions.panel import WORK, eligible

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.questions.panel import Words

PREFIX = 4
MIN_MOVE = 3
SEED = 2865
VARIANTS = ("full", "outside", "subset", "shuffled")


class Frame(NamedTuple):
    """One row A X T . and another row H A Y T ? with A and T retained."""

    group: Words
    after: str
    first: str
    before: str
    tail: Words

    def columns(self) -> list[str]:
        """Use blanks for absent positions."""
        return [
            " ".join(self.group),
            self.after,
            self.first,
            self.before,
            " ".join(self.tail),
        ]


def rows(form: str, variant: str) -> Iterator[tuple[Words, str]]:
    """Yield each distinct eligible row once, with a source ID for auditing."""
    # The control that redistributes End marks does so within word counts.
    # The guard below keeps this operation independent of spelling and order.
    remove: set[int] = set()
    endings: dict[int, list[str]] = {}
    rng = random.Random(SEED)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    if variant == "subset":
        with (DEST / "train.owners").open(encoding="utf-8") as names:
            drop = 0
            n = 0
            for name in names:
                n += 1
                drop += name.strip() == "CK"
            remove.update(rng.sample(range(n), drop))
    if variant == "shuffled":
        with (DEST / "train.txt").open(encoding="utf-8") as src:
            for line in src:
                tokens = tuple(line.casefold().split())
                if eligible(tokens):
                    endings.setdefault(len(tokens), []).append(tokens[-1])
        for marks in endings.values():
            rng.shuffle(marks)
    seen: set[str] = set()
    with (
        (DEST / "train.txt").open(encoding="utf-8") as src,
        (DEST / "train.owners").open(encoding="utf-8") as names,
        (DEST / "train.ids").open(encoding="ascii") as ids,
    ):
        for i, (line, owner, uid) in enumerate(zip(src, names, ids, strict=True)):
            if i in remove or (variant == "outside" and owner.strip() == "CK"):
                continue
            if not endings and not line.endswith(form + "\n"):
                continue
            tokens = tuple(line.casefold().split())
            if not eligible(tokens):
                continue
            if endings and endings[len(tokens)].pop() != form:
                continue
            key = " ".join(tokens[:-1])
            if key not in seen:
                seen.add(key)
                yield tuple(map(sys.intern, tokens[:-1])), uid.strip()


def cuts(words: Words, *, split: bool) -> Iterator[tuple[Words, str, Words]]:
    """Align two nonempty Collections allowing one position between them."""
    for i in range(1, min(PREFIX, len(words) - 1) + 1):
        group = words[:i]
        tail = words[i:]
        yield group, "", tail
        if len(tail) >= 2:
            yield group, tail[0], tail[1:]
        if split and "'" in group[-1]:
            root, _, rest = group[-1].partition("'")
            if root and rest:
                yield (*group[:-1], root), "'" + rest, tail


def aligned(variant: str) -> Iterator[tuple[Frame, str, str]]:
    """Find all contrasts sharing their opening Collection and remaining words."""
    questions: dict[tuple[Words, Words], list[tuple[str, str, str]]] = {}
    count = 0
    for question, uid in rows("?", variant):
        count += 1
        for group, before, tail in cuts(question[1:], split=False):
            questions.setdefault((group, tail), []).append((question[0], before, uid))
    print(variant, count, "distinct questions", len(questions), "frames", flush=True)
    count = 0
    for statement, uid in rows(".", variant):
        count += 1
        for group, after, tail in cuts(statement, split=True):
            for first, before, other in questions.get((group, tail), ()):
                if after == before and (after or len(group) > 1):
                    # The exact same row pair occurs at the first cut.
                    continue
                yield Frame(group, after, first, before, tail), uid, other
    print(variant, count, "distinct statements", flush=True)


def learn(variant: str) -> None:
    """Keep all row witnesses, plus empirical locations of the mobile Masses."""
    folder = WORK / variant
    folder.mkdir(exist_ok=True, parents=True)
    moved: Counter[str] = Counter()
    inserted: Counter[str] = Counter()
    total = 0
    with (folder / "alignments.tsv").open("w", encoding="utf-8") as out:
        for frame, left, right in aligned(variant):
            out.write("\t".join([*frame.columns(), left, right]) + "\n")
            total += 1
            if frame.after == frame.first and not frame.before:
                moved[frame.first] += 1
            if not frame.after and not frame.before:
                inserted[frame.first] += 1
    print(total, "alignments")
    print("Moved", [x for x in moved.most_common() if x[1] >= MIN_MOVE])
    print("Inserted", inserted.most_common(12))
    mobile = {k for k, v in moved.items() if v >= MIN_MOVE}
    locate(variant, mobile)


def locate(variant: str, mobile: set[str]) -> None:
    """Describe the two adjacent positions relative to masses that moved."""
    folder = WORK / variant
    frequencies: Counter[str] = Counter()
    starts: Counter[str] = Counter()
    slots: Counter[str] = Counter()
    before: Counter[str] = Counter()
    following: Counter[str] = Counter()
    for row, _ in rows(".", variant):
        frequencies.update(row)
        for i in range(1, min(PREFIX, len(row) - 1) + 1):
            start = " ".join(row[:i])
            starts[start] += 1
            if row[i] in mobile:
                slots[start] += 1
        for x, y in pairwise(row):
            if y in mobile:
                before[x] += 1
            if x in mobile:
                following[y] += 1
    with (folder / "starts.tsv").open("w", encoding="utf-8") as out:
        for opening, n in starts.items():
            if slots[opening]:
                out.write(f"{opening}\t{n}\t{slots[opening]}\n")
    with (folder / "frequencies.tsv").open("w", encoding="utf-8") as out:
        for word, n in frequencies.items():
            out.write(f"{word}\t{n}\t{before[word]}\t{following[word]}\n")


def main() -> None:
    """Build the tables for the main experiment or a control."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=VARIANTS, default="full", nargs="?")
    learn(parser.parse_args().variant)


if __name__ == "__main__":
    main()
