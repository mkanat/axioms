"""Separate prose prefixes from their hidden names and following punctuation."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.name_endings.forms import LOWER, OUT, SOURCE, UPPER, form

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

MIN_BEFORE = 6
MAX_SIZE = 6


class Item(NamedTuple):
    """The predictor gets only words up to this position, including the head."""

    at: int
    full: str
    source: str


def title_allowed(words: list[str]) -> bool:
    """Select one through six alphabetic Masses with capitalized endpoints."""
    return (
        1 <= len(words) <= MAX_SIZE
        and len(words[0]) >= 3
        and form(words[0]) == UPPER
        and form(words[-1]) == UPPER
        and all(w.isalpha() for w in words)
    )


def inventory(rows: Iterable[str]) -> set[str]:
    """Build a reference list for this experiment only."""
    return {row.strip() for row in rows if title_allowed(row.split())}


def interior(words: list[str], at: int) -> bool:
    """Require a fresh head away from a sentence-opening period or capital."""
    return (
        at >= MIN_BEFORE
        and form(words[at - 1]) == LOWER
        and not any(w.casefold() == words[at].casefold() for w in words[:at])
    )


def mentions(
    words: list[str], own: str, known: set[str], extra: set[str]
) -> Iterator[Item]:
    """Use each maximal, nonoverlapping, exact title mention at most once."""
    i = 0
    n = len(words)
    while i < n:
        if len(words[i]) < 3 or form(words[i]) != UPPER:
            i += 1
            continue
        for j in range(min(i + MAX_SIZE, n), i, -1):
            if j != n and form(words[j]) == UPPER:
                continue
            label = " ".join(words[i:j])
            if label in known or label in extra:
                if label != own and interior(words, i):
                    yield Item(i, label, "train" if label in known else "held")
                i = j
                break
        else:
            i += 1


def initials(words: list[str]) -> Iterator[Item]:
    """Read an independent reference from capital initials in parentheses."""
    for i in range(MIN_BEFORE + 2, len(words) - 2):
        if words[i] != "(" or words[i + 2] != ")":
            continue
        code = words[i + 1]
        if not 2 <= len(code) <= MAX_SIZE or not code.isalpha() or not code.isupper():
            continue
        # Keep the first backward match. Lowercase insertions supply no initials.
        letters = ""
        for j in range(i - 1, max(i - MAX_SIZE, MIN_BEFORE) - 1, -1):
            kind = form(words[j])
            if kind == LOWER:
                continue
            if kind != UPPER:
                break
            letters = words[j][0] + letters
            if not code.endswith(letters):
                break
            if letters == code:
                if (
                    len(words[j]) >= 3
                    and form(words[i - 1]) == UPPER
                    and interior(words, j)
                    and code not in words[:j]
                ):
                    yield Item(j, " ".join(words[j:i]), code)
                break


def prepare(source: Path, root: Path, split: str) -> None:
    """Choose one position per page per task by its ID and position alone."""
    with (source / "train.titles").open(encoding="utf-8") as titles:
        known = inventory(titles)
    with (source / f"{split}.titles").open(encoding="utf-8") as titles:
        extra = inventory(titles)
    print("Reference inventories", len(known), len(extra), len(extra - known))
    counts: Counter[tuple[str, str]] = Counter()
    root.mkdir(parents=True, exist_ok=True)
    with (
        (source / f"{split}.ids").open(encoding="utf-8") as docs,
        (source / f"{split}.titles").open(encoding="utf-8") as names,
        (source / f"{split}.txt").open(encoding="utf-8") as lines,
        (root / f"{split}.txt").open("w", encoding="utf-8") as visible,
        (root / f"{split}.keys").open("w", encoding="utf-8") as hidden,
        (root / f"{split}.letters").open("w", encoding="utf-8") as clues,
    ):
        for uid, name, text in zip(docs, names, lines, strict=True):
            counts[("all", "pages")] += 1
            page = uid.strip()
            words = text.split()
            for kind, cases in [
                ("mention", list(mentions(words, name.strip(), known, extra))),
                ("letters", list(initials(words))),
            ]:
                counts[(kind, "occurrences")] += len(cases)
                if not cases:
                    continue
                pos, full, info = min(cases, key=lambda c: number(f"{page}/{c.at}"))
                counts[(kind, "chosen")] += 1
                counts[(kind, "long")] += " " in full
                counts[(kind, "held")] += info == "held"
                prefix = " ".join(words[: pos + 1])
                # The ordinary completion interface takes no article ID or label.
                visible.write(prefix + "\n")
                hidden.write(f"{page}\t{pos}\t{kind}\t{full}\t{info}\n")
                if kind == "letters":
                    clues.write(f"{prefix}\t{info}\n")
    for tag, count in sorted(counts.items()):
        print(*tag, count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    prepare(SOURCE, OUT, args.split)
