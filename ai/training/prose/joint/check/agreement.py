"""Compare second votes for deciding whether to keep the primary change."""

from __future__ import annotations

import argparse
import csv
from bisect import bisect_right
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.collect import Corpus, words
from ai.training.prose.joint.check.replay import CHOICES, WIDTH
from ai.training.prose.joint.check.stability import Cut, compare, small_votes

if TYPE_CHECKING:
    from ai.training.prose.joint.check.constraint import Vote
    from ai.training.prose.joint.check.stability import Replies


def propose(row: Replies, smaller: Vote) -> tuple[str, Replies]:
    """Keep the original change only where the other method agrees."""
    w = row["W"]
    full = row["rank"] % WIDTH == w
    matches, run = divmod(smaller.ballot.rank, WIDTH)
    exists = matches == w
    old, y = row["one"], row["policy_primary"]
    if matches > w or exists != (run == w) or (full and not exists):
        raise ValueError("Inconsistent matching lengths")
    if smaller.distance or smaller.y != row["raw_joint"] or old == y:
        raise ValueError("Inconsistent votes")
    if exists and smaller.y != row["vote_nearest"]:
        raise ValueError(
            "Alignment of all last W positions did not force the same vote"
        )
    scope = "winner" if full else "other" if exists else "absent"
    checked = {
        f"with_{rule}": y if y == row[f"vote_{rule}"] else old for rule in CHOICES
    }
    return scope, {
        "one": old,
        "policy_primary": y,
        "keep_joint": row["keep_joint"],
        "winner_full": y if full else old,
        "any_full": y if exists else old,
        **checked,
    }


def issue(source: Corpus) -> None:
    """Store proposed words and the three groups before reading the reference."""
    with (
        (source.work / "stability.tsv").open(encoding="utf-8") as raw,
        (source.work / "agreement.tsv").open("w", encoding="utf-8", newline="") as out,
    ):
        reader = csv.DictReader(raw, delimiter="\t")
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        first = True
        for row, (n, hidden) in zip(reader, small_votes(source), strict=True):
            if int(row["cut"]) != n:
                raise ValueError("Unmatched opening")
            group, replies = propose({k: int(v) for k, v in row.items()}, hidden[0])
            if first:
                writer.writerow(("cut", "group", *replies))
                first = False
            writer.writerow((n, group, *replies.values()))


def report(source: Corpus) -> None:
    """Retain the first sampled change separately per group and article."""
    pages = words(source.prose / source.split / "pages")
    groups: dict[str, list[Cut]] = defaultdict(list)
    with (source.work / "agreement.tsv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            n = int(row.pop("cut"))
            label = row.pop("group")
            page = pages[bisect_right(source.first, n) - 1]
            cut = Cut(
                n, (), page, source.opening(n)[1], {k: int(v) for k, v in row.items()}
            )
            groups["all"].append(cut)
            groups[label].append(cut)
    print(
        "scope method n pages changed_pages agreement control different gain loss up down"
    )
    for label, cuts in groups.items():
        first: dict[int, Cut] = {}
        for c in cuts:
            first.setdefault(c.page, c)
        compare(label, cuts)
        compare("first_" + label, list(first.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("issue", "report"))
    args = parser.parse_args()
    (issue if args.action == "issue" else report)(Corpus(args.dataset))
