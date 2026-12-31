"""Publish the full set of ordinary successes after scoring, with article credits."""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from typing import NamedTuple

from ai.training.alternates.reversal.evaluate import traces
from ai.training.alternates.reversal.prepare import ROOT
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs


class Reply(NamedTuple):
    """One complete answer and its first successful occurrence."""

    prefix: str
    written: str
    support: int
    training_row: int
    test_row: int


def outcomes() -> tuple[dict[int, Reply], Counter[int], set[int]]:
    """Read the checked replies and preserve repeated answers as counts."""
    with (ROOT / "witnesses").open(encoding="utf-8") as rows:
        earlier = {int(row[0]): int(row[3]) for row in csv.reader(rows, delimiter="\t")}
    found = {}
    success: Counter[int] = Counter()
    first = set()
    with (ROOT / "hits").open(encoding="utf-8") as records:
        for row in csv.reader(records, delimiter="\t"):
            scope, u, _, support, _, r, _, _, left, right, tags = row
            if "ordinary" not in tags.split(","):
                continue
            x = int(u)
            if scope == "first":
                first.add(x)
                continue
            success[x] += 1
            found.setdefault(
                x, Reply(left + " (", right + " )", int(support), earlier[x], int(r))
            )
    return found, success, first


def report() -> None:
    """Join first witnesses for attribution only after training and testing finish."""
    found, success, first = outcomes()
    attempts = Counter(r.x for r in traces())
    out = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    out.writerow(
        [
            "prefix",
            "written",
            "support_pages",
            "attempts",
            "correct",
            "first_correct",
            "training_row",
            "training_title",
            "training_url",
            "test_row",
            "test_title",
            "test_revision",
        ]
    )
    source = Articles("train")
    with Paragraphs("train") as additional:
        for x, item in sorted(
            found.items(), key=lambda pair: pair[1].prefix.casefold()
        ):
            y = source.by_row(item.training_row)
            z = additional.by_row(item.test_row)
            out.writerow(
                [
                    item.prefix,
                    item.written,
                    item.support,
                    attempts[x],
                    success[x],
                    int(x in first),
                    item.training_row,
                    y.title,
                    f"https://en.wikipedia.org/?curid={y.page}",
                    item.test_row,
                    z.title,
                    z.revision_url,
                ]
            )


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    report()
