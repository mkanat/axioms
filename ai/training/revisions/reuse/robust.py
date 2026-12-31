"""Check whole answers after removing exposed targets and influential pages."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.revisions.reuse.depth import LENGTH, eligible, read
from ai.training.revisions.reuse.issue import folder, ordered, shards
from ai.training.revisions.reuse.measure import Match, versions
from ai.training.revisions.reuse.reveal import joined
from ai.training.revisions.reuse.score import table

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.reuse.measure import Edits
    from ai.training.revisions.reuse.score import Row


class Task(NamedTuple):
    """All wordings and the new paragraph addresses, after writing."""

    page: int
    old: list[str]
    new: list[str]
    indices: list[int]
    lead: list[str]
    edits: dict[str, Edits]


def collect(run: str, method: str) -> Iterator[Task]:
    """Recover exact new addresses, including previous high-confidence alignment."""
    pair = method == "paired"
    work = folder(run, paired=pair)
    n = shards(run)
    if method == "depth":
        for (article, truth), response in zip(
            eligible(work, n), read(work, n), strict=True
        ):
            if response.page != truth.page:
                raise ValueError("Mismatched page")
            yield Task(
                response.page,
                article.following[LENGTH - 1 :],
                truth.body[LENGTH - 1 :],
                list(range(truth.first + LENGTH, truth.first + len(truth.body) + 1)),
                [truth.lead, *truth.body[: LENGTH - 1]],
                response.edits,
            )
        return
    sample = "dev" if run == "pilot" else run
    where = (
        {item[0].page: [v.new for v in item[1:]] for item in ordered(sample)}
        if pair
        else {}
    )
    for record, truth in joined(work, n, paired=pair):
        if not record.proposals:
            continue
        ids = (
            where[truth.page]
            if pair
            else list(range(truth.first + 1, truth.first + len(truth.body) + 1))
        )
        yield Task(
            truth.page,
            record.article.following,
            truth.body,
            ids,
            [truth.lead],
            versions(record, paired=pair),
        )


def contrasts(mode: str) -> list[tuple[str, str]]:
    """Assess identical cohorts under the original and simpler comparisons."""
    if mode == "depth":
        return [
            ("aligned_extend", "copy"),
            ("aligned_extend", "first_extend"),
            ("aligned_extend", "ordinal_extend"),
            ("aligned_extend", "aligned_repeated"),
            ("aligned_repeated", "first_repeated"),
        ]
    common = [
        ("signed", "copy"),
        ("signed", "touch"),
        ("signed", "unsigned"),
        ("signed", "exact_letters"),
        ("signed", "other_signed"),
        ("extend", "copy"),
        ("repeated", "copy"),
        ("extend", "repeated"),
        ("again", "union"),
    ]
    if mode == "paired":
        common.extend([("signed", "first_row"), ("extend", "first_row")])
    return common


def unexposed(item: Task, seen: set[int], *, paired: bool) -> list[str]:
    """Mask only references to prevent credit. Keep every eligible old request."""
    earlier = set(item.lead)
    filtered = []
    for i, new in zip(item.indices, item.new, strict=True):
        filtered.append("\0" if i in seen or new in earlier else new)
        if paired:
            earlier.add(new)
    return filtered


class Influence:
    """Page differences and conservative deletion of the most favorable pages."""

    def __init__(self, method: str) -> None:
        """Compute all contrasts on the very same pages and exact paragraphs."""
        self.pairs = contrasts(method)
        self.methods = sorted({name for pair in self.pairs for name in pair})
        self.data: dict[tuple[str, str, str], list[int]] = defaultdict(list)
        self.paired = method == "paired"

    def score(self, screen: str, item: Task, truth: list[str]) -> None:
        """Count exact results under every intervention without reissuing text."""
        m = Match(item.old, truth, paired=self.paired)
        all_rows: dict[str, int] = {}
        first: dict[str, int] = {}
        for name in self.methods:
            edits = item.edits.get(name)
            all_rows[name] = m.score(edits).net if edits else 0
            first[name] = m.score({min(edits): edits[min(edits)]}).net if edits else 0
        for a, b in self.pairs:
            self.data[(screen, a, b)].append(all_rows[a] - all_rows[b])
            if b == "copy":
                self.data[(screen + "_first", a, b)].append(first[a] - first[b])

    def rows(self) -> Iterator[Row]:
        """Delete only positive contributions, retaining every loss."""
        for labels, items in sorted(self.data.items()):
            net = sum(items)
            positive = sorted((z for z in items if z > 0), reverse=True)
            negative = [z for z in items if z < 0]
            yield (
                *labels,
                net,
                len(positive),
                len(negative),
                sum(positive),
                -sum(negative),
                max(positive, default=0),
                min(negative, default=0),
                *(net - sum(positive[:k]) for k in (1, 5, 10)),
            )


def run(sample: str, mode: str) -> None:
    """Skip the exposure screen in the extra reserve drawn from the training files."""
    overlap: set[int] = set()
    if sample != "reserve":
        raw = "dev" if sample == "pilot" else sample
        with (ROOT / "links" / f"{raw}.repeats.tsv").open(encoding="ascii") as rows:
            overlap.update(int(row.split("\t", 1)[0]) for row in rows)
    report = Influence(mode)
    for item in collect(sample, mode):
        report.score("all", item, item.new)
        if sample != "reserve":
            report.score("clear", item, unexposed(item, overlap, paired=report.paired))
    path = folder(sample, paired=report.paired) / ("influence." + mode + ".tsv")
    table(
        path,
        "screen method other net up down plus minus highest lowest drop1 drop5 drop10",
        report.rows(),
    )


def main() -> None:
    """Report fixed influence checks separately for every problem."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=("pilot", "dev", "test", "reserve"))
    parser.add_argument("mode", choices=("blind", "paired", "depth"))
    args = parser.parse_args()
    if args.mode == "paired" and args.sample == "reserve":
        parser.error("Reserve uses blind outcomes only")
    run(args.sample, args.mode)


if __name__ == "__main__":
    main()
