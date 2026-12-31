"""Check whether word combinations survive removing punctuation and numbers."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.exposure import present
from ai.training.descriptions.checks.inventory import records, suffixes
from ai.training.descriptions.checks.ledger import read, read_pages, rule
from ai.training.descriptions.checks.novel import inspect
from ai.training.descriptions.checks.panels import roster
from ai.training.descriptions.checks.requests import location, verify
from ai.training.descriptions.checks.score import publish

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.inventory import Found
    from ai.training.descriptions.checks.ledger import Page
    from ai.training.descriptions.checks.panels import Roster
    from ai.training.descriptions.checks.score import Row


def alphabetic(seq: Words) -> Words:
    """Keep exactly the tokens consisting entirely of alphabetic characters."""
    return tuple(x for x in seq if x.isalpha())


def load(path: Path) -> dict[Words, bool]:
    """Require recorded searches in both projected sources."""
    verify(path.with_suffix(".sha256"), path)
    forms = {}
    with path.open(encoding="utf-8") as lines:
        for s in lines:
            a, b, phrase = s.rstrip("\n").split("\t")
            key = tuple(phrase.split())
            if not key or alphabetic(key) != key or key in forms:
                raise ValueError("Invalid letter projection")
            forms[key] = bool(int(a) or int(b))
    return forms


def groups(
    raw: Words,
    found: Found,
    page: Page,
    prefix: Words,
    training: dict[Words, bool],
) -> Iterator[str]:
    """Start with original novel phrases, then examine the same projected query."""
    if not raw or not found.fresh():
        return
    yield "new"
    if any(ch.isdigit() for w in raw for ch in w):
        yield "with_digit"
    else:
        yield "without_digit"
    words = alphabetic(raw)
    if not words:
        yield "no_words"
        return
    if len(words) == len(raw):
        yield "entirely_alphabetic"
    if len(words) >= 3:
        yield "three_words"
    yield from projected(words, page, prefix, training)


def projected(
    words: Words,
    page: Page,
    prefix: Words,
    training: dict[Words, bool],
) -> Iterator[str]:
    """Find surviving words anywhere in either projected source or visible row."""
    if words not in training:
        raise ValueError("Rerun replay including this writer")
    if training[words]:
        yield "known_after_removal"
        return
    p = alphabetic(page.paragraph)
    if present(words, p) or present(words, alphabetic(prefix)):
        yield "visible_after_removal"
        return
    yield "new_after_removal"
    if len(words) < 3:
        return
    yield "new_three"
    clean = page.status == "present" and page.shared == "clear"
    if clean:
        yield "new_three_clear"
    if any(w not in p and w not in prefix for w in words):
        yield "new_three_nonlocal_word"
        if clean:
            yield "new_three_clear_nonlocal_word"
    else:
        yield "new_three_all_local"


@dataclass(slots=True)
class Panel:
    """Count equal projections separately from entire exact answers."""

    targets: int = 0
    answers: int = 0
    exact: int = 0
    same_words: int = 0
    pages: set[int] = field(default_factory=set)
    hit_pages: set[int] = field(default_factory=set)
    forms: set[Words] = field(default_factory=set)
    hit_forms: set[Words] = field(default_factory=set)

    def add(
        self,
        i: int,
        expected: Words,
        actual: Words,
        *,
        eligible: bool,
        proposed: bool,
    ) -> None:
        """Apply the same filter to proposals, including the wrong ones."""
        self.answers += proposed
        if not eligible:
            return
        self.targets += 1
        self.pages.add(i)
        words = alphabetic(expected)
        if words:
            self.forms.add(words)
            self.same_words += words == alphabetic(actual)
        if expected == actual:
            if not proposed:
                raise ValueError("Exposure changed on identical wording")
            self.exact += 1
            self.hit_pages.add(i)
            if words:
                self.hit_forms.add(words)

    def stats(self) -> dict[str, int]:
        """Check for repeated alphabetic forms in otherwise distinct answers."""
        return {
            "targets": self.targets,
            "proposed": self.answers,
            "exact": self.exact,
            "same_words": self.same_words,
            "pages": len(self.pages),
            "hit_pages": len(self.hit_pages),
            "forms": len(self.forms),
            "hit_forms": len(self.hit_forms),
        }


def compare(
    samples: Sequence[Roster],
    forms: dict[Words, bool],
    folder: Path,
    path: Path,
    split: str,
) -> Iterator[Row]:
    """Compare full descriptions or tails of at least two remaining tokens."""
    partial = path.name.endswith(".prefix.tsv")
    name = rule(path, split, partial=partial)
    kind = "prefix" if partial else "blank"
    base = f"{split}.{name}" + (".prefix" if partial else "")
    exposures = inspect(folder / f"{base}.exposure.tsv", samples, path, partial=partial)
    pages = [r.page for r in samples]
    if partial:
        truth = suffixes(folder / f"{split}.truth.prefix.tsv", pages)
    else:
        truth = (r.record.whole for r in samples)
    stream = read(path, pages, partial=partial)
    roster_keys = ((p, k) for p in pages for k in p.cuts(partial=partial))
    counts = defaultdict(Panel)
    for (p, k), w, (_, v), answer in zip(
        roster_keys, truth, exposures, stream, strict=True
    ):
        y = p.label[k:]
        if not p.paired() or (partial and len(y) < 2):
            continue
        x = answer.words if answer.state == "end" else ()
        first = set(groups(y, w, p, p.label[:k], forms))
        second = set(groups(x, v, p, p.label[:k], forms))
        if y == x and first != second:
            raise ValueError("Different filters for the same query")
        for g in first | second:
            counts[g].add(p.ordinal, y, x, eligible=g in first, proposed=g in second)
    for group, data in sorted(counts.items()):
        yield {"writer": name, "task": kind, "group": group, **data.stats()}


def run(split: str, paths: Sequence[Path], *, pilot: bool) -> None:
    """Save both opportunity and precision counts for each group."""
    folder = location(split, pilot=pilot)
    pages = list(read_pages(split, pilot=pilot))
    samples = roster(pages, records(folder / f"{split}.truth.tsv", pages))
    forms = load(folder / f"{split}.alphabetic.tsv")
    all_rows = []
    for path in paths:
        rows = list(compare(samples, forms, folder, path, split))
        all_rows.extend(rows)
        for r in rows:
            if r["group"] == "new_three":
                print(
                    r["writer"], r["task"], r["exact"], "of", r["targets"], flush=True
                )
    publish(folder / f"{split}.letters.tsv", all_rows)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("files", nargs="+", type=Path)
    cmd.add_argument("--pilot", action="store_true")
    args = cmd.parse_args()
    run(args.split, args.files, pilot=args.pilot)
