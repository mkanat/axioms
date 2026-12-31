"""Confirm real retention and contraction witnesses in the original training pages."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import split as partition
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.corpus.revisions.audit import priority
from ai.training.corpus.revisions.prepare import DEST
from ai.training.revisions.locations.construct.observations import ask, grade, issue

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path


class Witness(NamedTuple):
    """Examine one training address at a time, at a stated extent of context."""

    page: int
    label: str
    question: str


def witnesses(work: Path, counts: Counter[str]) -> Iterator[Witness]:
    """Use a fixed occurrence sample independently of the content of those pages."""
    with (
        (work / "questions").open(encoding="utf-8") as questions,
        (work / "evidence").open(encoding="ascii") as answers,
    ):
        for number, (prompt, reply) in enumerate(zip(questions, answers, strict=True)):
            counts["queries"] += 1
            gap = int(prompt.split("\t", 1)[0])
            evidence = issue.item(reply, gap)
            sample = priority("construct-witness", number) % 1024 == 0
            extras = priority("construct-loss", number) % 128 == 0
            checks = (
                ("near_stay", evidence.near.kept_page, sample),
                ("far_stay", evidence.far.kept_page, sample),
                ("near_loss", evidence.near.lost_page, sample or extras),
                ("far_loss", evidence.far.lost_page, sample or extras),
            )
            for label, page, take in checks:
                if page:
                    counts[label] += 1
                    if take:
                        yield Witness(page, label, prompt)


def locate(used: Iterable[int]) -> dict[int, int]:
    """Recover the page ordinal from IDs, ignoring the date and revision fields."""
    wanted = set(used)
    with (DEST / "train.dates.tsv").open("rb") as pages:
        index = {
            page: i
            for i, line in enumerate(pages)
            if (page := int(line.split(b"\t", 1)[0])) in wanted
        }
    if index.keys() != wanted or any(partition(str(p)) != "train" for p in index):
        raise ValueError("Evidence outside training")
    return index


def allowed(row: str, x: str, y: str, *, wide: bool, lost: bool) -> bool:
    """Check uniqueness of the two literal alternatives including overlapping uses."""
    _, a, b, donor, c, d = row.removesuffix("\n").split("\t")
    left = [a, b] if wide and a else [b]
    right = [c, d] if wide and d else [c]
    empty = left + right
    full = left + donor.split() + right
    before = [ask.START, *x.split(), ask.END]
    after = [ask.START, *y.split(), ask.END]

    def count(words: list[str], phrase: list[str]) -> int:
        return sum(words[i : i + len(phrase)] == phrase for i in range(len(words)))

    return (
        count(before, full) == 1
        and count(before, empty) == 0
        and count(after, full) == int(not lost)
        and count(after, empty) == int(lost)
    )


def run(work: Path) -> None:
    """Open training text at a sampled witness only after every query is decided."""
    counts: Counter[str] = Counter()
    samples = list(witnesses(work, counts))
    index = locate(w.page for w in samples)
    counts["distinct_pages"] = len(index)
    earlier = Articles("train")
    with Paragraphs("train") as later:
        for item in samples:
            old = earlier.by_id(item.page)
            page = later.page(index[item.page])
            x = earlier.paragraphs(old)[0]
            y = later.text(page.first)
            if page.page != item.page or not allowed(
                item.question,
                x,
                y,
                wide=item.label.startswith("far"),
                lost=item.label.endswith("loss"),
            ):
                raise ValueError("Incorrect observation on a training page")
            counts["checked_" + item.label] += 1
    with (work / "verified.tsv").open("w", encoding="ascii") as out:
        for key, value in sorted(counts.items()):
            print(key, value, file=out, sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(grade.BASE / parser.parse_args().split)
