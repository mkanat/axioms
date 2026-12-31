"""Measure the contribution of the letter O and the omission of one word."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from io import StringIO
from typing import TYPE_CHECKING

from ai.training.initials.realign.paths import paths
from ai.training.initials.realign.predict import read
from ai.training.initials.realign.witnesses.labels import ROOT, questions, save
from ai.training.initials.realign.witnesses.score import HEADER, Result, paired

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.realign.witnesses.labels import Question
    from ai.training.initials.realign.witnesses.score import Comparison

type Group = tuple[str, str, str]
SPLIT = ("reverse", "start", "agree", "part23_reverse", "part23_start")
PARTS = ("all", "other", "O", "O_with_of", "O_without_of")


def check_choice(q: Question, mask: str) -> None:
    """Verify the parent supplied the specified one-word omission control."""
    prior = tuple(q.names[-1].split())

    def uses(bits: str) -> int:
        return sum(
            bit == "1" and word == "of"
            for bit, word in zip(bits, prior[-len(bits) :], strict=True)
        )

    if mask != min(paths(prior, q.short), key=uses):
        raise ValueError("Unexpected choice for literal omission")


def parts(q: Question) -> tuple[str, ...]:
    """Define groups without referring to any proposed or witnessed width."""
    if not q.short.startswith("O"):
        return "all", "other"
    candidate = any(name.startswith("of ") for name in q.names)
    return "all", "O", "O_with_of" if candidate else "O_without_of"


def names(r: dict[str, str]) -> Iterator[str]:
    """Apply the literal control also to the smaller original Reverse subsets."""
    yield r["channel"]
    if r["source"] == "train" and r["channel"] == "reverse":
        if r["first_pair"] == "1":
            yield "first"
        if r["overlap"] == "0":
            yield "clean"
        if int(r["support_pages"]) >= 2:
            yield "multiple"
        if r["seen"] == "0":
            yield "unseen"
        if r["any_seen"] == "0":
            yield "all_unseen"


def comparisons(channel: str, part: str) -> Iterator[Comparison]:
    """Keep the contrast on wholly disjoint pages free of full-data markers."""
    disjoint = channel.startswith("part23_")
    primary = "01" if disjoint else "single"
    transfer = "otherS01" if disjoint else "otherS"
    yield primary, "of"
    if part != "all":
        yield primary, "near"
        yield primary, "keep01" if disjoint else "keep"
    if disjoint or channel == "reverse":
        yield transfer, "of"
        if part != "all":
            yield transfer, "near"


def grouped(split: str) -> dict[Group, list[Result]]:
    """Verify the control before adding evidence or marking groups."""
    cases = {(q.row, q.column): q for q in questions(split)}
    predictions = dict(read(split))
    for key, q in cases.items():
        check_choice(q, predictions[key]["of"])
    result: dict[Group, list[Result]] = defaultdict(list)
    with (ROOT / f"{split}.labels.tsv").open(encoding="utf-8") as stream:
        for r in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE):
            where = int(r["row"]), int(r["column"])
            q = cases[where]
            pair = q.short, r["name"].casefold()
            item = Result(q.page, pair, int(r["width"]), predictions[where])
            for channel in names(r):
                for part in (
                    parts(q)
                    if r["source"] == "train" and channel in SPLIT
                    else ("all",)
                ):
                    result[(r["source"], channel, part)].append(item)
    for channel in SPLIT:
        for part in PARTS:
            result.setdefault(("train", channel, part), [])
    return result


def score(split: str) -> None:
    """Save group sizes and paired changes including ties, losses and gains."""
    output = StringIO()
    output.write("\t".join((*HEADER[:2], "subset", *HEADER[2:])) + "\n")
    for group, items in sorted(grouped(split).items()):
        _, channel, part = group
        for a, b in comparisons(channel, part):
            counts = paired(items, a, b)
            output.write("\t".join((*group, a, b, *map(str, counts))) + "\n")
    save(ROOT / f"{split}.of.tsv", output.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    score(parser.parse_args().split)
