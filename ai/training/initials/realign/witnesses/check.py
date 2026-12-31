"""Cross-check the delimiter scan, question locations and evidence in the raw splits."""

from __future__ import annotations

import argparse
import csv
import re
from functools import lru_cache
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.initials.realign.paths import portion
from ai.training.initials.realign.witnesses.labels import HEADER, ROOT, starts

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words

NAME = rb"([^() \n]+(?: [^() \n]+){1,9})"
SHORT = rb"([A-Z]{2,7})"
START = re.compile(rb"^" + NAME + rb" \( " + SHORT + rb" \)(?= |$)")
REVERSE = re.compile(rb"(?:^| )" + SHORT + rb" \( " + NAME + rb" \)(?= |$)")


def scan(row: int, line: bytes) -> Iterator[bytes]:
    """Express both literal searches independently using the paragraph string."""
    if b" ( " not in line:
        return
    start = START.search(line)
    if start:
        name, short = start.groups()
        col = name.count(b" ") + 1
        yield f"{row}\t{col}\tstart\t".encode() + short + b"\t" + name + b"\n"
    for match in REVERSE.finditer(line):
        short, name = match.groups()
        col = line.count(b" ", 0, match.start(2)) - 1
        yield f"{row}\t{col}\treverse\t".encode() + short + b"\t" + name + b"\n"


def check_scan(split: str) -> None:
    """Verify every scanner record, including discarded sources."""
    n = 0
    with (
        (DEST / f"{split}.txt").open("rb") as text,
        (ROOT / f"{split}.marked").open("rb") as witnesses,
    ):
        for i, line in enumerate(text):
            for record in scan(i, line):
                if record != witnesses.readline():
                    raise ValueError(f"Inconsistent boundary on {split} row {i}")
                n += 1
        if witnesses.read(1):
            raise ValueError("Trailing boundary")
    print(split, n, "raw marks verified")


def check_source(label: dict[str, str], words: Words, which: str) -> None:
    """Reconstruct the entire named interval with both of its delimiters."""
    col = int(label[which + "_col"])
    channel = label["channel"]
    size = int(label["width"])
    if channel.endswith("reverse") or (channel == "agree" and which == "ref"):
        prefix = words[col - 1 : col + 1]
        name = words[col + 1 : col + 1 + size]
        valid = prefix == (label["short"], "(") and words[col + size + 1] == ")"
    else:
        name = words[:col]
        valid = words[col : col + 3] == ("(", label["short"], ")")
    observed = " ".join(name)
    target = label["name"]
    if channel.startswith("fold_"):
        observed = observed.casefold()
        target = target.casefold()
    if not valid or observed != target or {"(", ")"}.intersection(name):
        raise ValueError("Source does not mark the named interval")


def check_labels(split: str) -> None:
    """Resolve every saved reference back to the paragraph that generated it."""
    books = {s: Articles(s) for s in {split, "train", "dev"}}

    @lru_cache(maxsize=128)
    def tokens(source: str, row: int, page_id: str) -> Words:
        book = books[source]
        page = book.by_row(row)
        if page.page != page_id:
            raise ValueError("Label page ID differs from the corpus")
        return tuple(book.paragraphs(page)[row - page.first].split())

    keys: set[tuple[str, str, int, int]] = set()
    pairs: set[tuple[str, str, str, str]] = set()
    with (ROOT / f"{split}.labels.tsv").open(encoding="utf-8") as raw:
        rows = csv.DictReader(raw, delimiter="\t", quoting=csv.QUOTE_NONE)
        if rows.fieldnames != list(HEADER):
            raise ValueError("Changed fields")
        for label in rows:
            source, channel = label["source"], label["channel"]
            row, col, width = (
                int(label["row"]),
                int(label["column"]),
                int(label["width"]),
            )
            key = source, channel, row, col
            if key in keys or source == split:
                raise ValueError("Repeated question or leaked split")
            keys.add(key)
            pair = source, channel, label["short"], label["name"].casefold()
            if (pair not in pairs) != bool(int(label["first_pair"])):
                raise ValueError("Inconsistent first witness")
            pairs.add(pair)
            words = tokens(split, row, label["page"])
            options = starts(words[:col], label["short"])
            if (
                width not in options
                or len(options) < 2
                or words[col : col + 3] != ("(", label["short"], ")")
                or " ".join(words[col - width : col]) != label["name"]
            ):
                raise ValueError("Question or proposed name differs from the corpus")
            ref_row, ref_page = int(label["ref_row"]), label["ref_page"]
            if channel.startswith("part23_") and portion(ref_page) < 2:
                raise ValueError("Undeclared witness source")
            if channel in {"article", "body"} and (
                (books[source].by_row(ref_row).first == ref_row)
                != (channel == "article")
            ):
                raise ValueError("Wrong paragraph category")
            check_source(label, tokens(source, ref_row, ref_page), "ref")
            if channel == "agree":
                if label["second_page"] == ref_page:
                    raise ValueError("Both directions came from one page")
                check_source(
                    label,
                    tokens(source, int(label["second_row"]), label["second_page"]),
                    "second",
                )
    print(split, len(keys), "label positions verified", len(pairs), "first pair flags")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan", nargs="+", choices=("train", "dev"), default=[])
    parser.add_argument("--labels", choices=("dev", "test"))
    args = parser.parse_args()
    for part in args.scan:
        check_scan(part)
    if args.labels:
        check_labels(args.labels)
