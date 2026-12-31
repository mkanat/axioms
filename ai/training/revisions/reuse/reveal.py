"""Open the concealed remainder of each page only after issuing all replies."""

from __future__ import annotations

import json
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.revisions.reuse.background import PAIRS, key, partition, split_name
from ai.training.revisions.reuse.issue import (
    arguments,
    decode,
    folder,
    ordered,
    shards,
    verified,
    write,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.revisions.reuse.issue import Written


class Outcome(NamedTuple):
    """Unmodified new rows, with date and provenance used only for auditing."""

    page: int
    version: int
    first: int
    day: str
    lead: str
    body: list[str]

    @property
    def period(self) -> str:
        """Distinguish apparent extraction changes from possible later revisions."""
        if self.day < "2023-10-01":
            return "early"
        return "late" if self.day >= "2024-01-01" else "between"


def dates(sample: str) -> Iterator[tuple[int, int, str]]:
    """Match the source date to the exact new revision."""
    with (PAIRS / f"{split_name(sample)}.dates.tsv").open(encoding="ascii") as file:
        for s in file:
            p, r, d = s.split()
            yield int(p), int(r), d


def whole(sample: str) -> Iterator[Outcome]:
    """Read every new article in order, irrespective of its overlap with the old."""
    name = split_name(sample)
    links = ROOT / "links"
    at = 0
    with (
        (links / f"{name}.pages").open(encoding="utf-8") as pages,
        (links / f"{name}.txt").open("rb") as raw,
    ):
        for line, (pid, rev, date) in zip(pages, dates(sample), strict=True):
            p, r, _, _, a, b, _ = line.split("\t", 6)
            n = int(b) - at
            if int(p) != pid or int(r) != rev or at != int(a) or n < 0:
                raise ValueError("Page metadata mismatch")
            body = list(islice(raw, n))
            if len(body) != n:
                raise ValueError("Truncated article")
            if n and partition(pid, sample):
                yield Outcome(
                    pid,
                    rev,
                    at,
                    date,
                    body[0].decode().removesuffix("\n"),
                    [s.decode().removesuffix("\n") for s in body[1:]],
                )
            at += n
        if next(raw, None) is not None:
            raise ValueError("Unassigned paragraphs")


def matched(sample: str) -> Iterator[Outcome]:
    """Use the exact assignment previously selected for the conditional study."""
    date = {(p, r): d for p, r, d in dates(sample)}
    for group in ordered(sample):
        a = group[0]
        yield Outcome(
            a.page,
            a.version,
            a.new,
            date[(a.page, a.version)],
            key(a.passage.new),
            [key(b.passage.new) for b in group[1:]],
        )


def encode(records: Iterable[Outcome]) -> Iterator[tuple[int, bytes]]:
    """Keep outcomes in distinct files from the earlier evidence."""
    for record in records:
        yield (
            record.page,
            (
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            ).encode(),
        )


def joined(work: Path, n: int, *, paired: bool) -> Iterator[tuple[Written, Outcome]]:
    """Verify every issued article, including all articles without any proposed edits."""
    count = 0
    for k in range(n):
        expected: dict[int, Outcome] = {}
        for line in verified(work, "truth", k):
            y = Outcome(*json.loads(line))
            if y.page in expected:
                raise ValueError("Duplicate new page")
            expected[y.page] = y
        for line in verified(work, "issued", k):
            proposed = decode(line)
            record = proposed.article
            a = record.head
            truth = expected.pop(a.page)
            if (a.version, a.new, key(a.passage.new)) != (
                truth.version,
                truth.first,
                truth.lead,
            ):
                raise ValueError("Different target article")
            if paired and len(record.following) != len(truth.body):
                raise ValueError("Unequal counts in matched comparison")
            count += 1
            yield proposed, truth
        # In the blind trial extra targets are pages without a 2023 lead.
        if paired and expected:
            raise ValueError("Missing matched page")
    if int((work / "issued.txt").read_text(encoding="ascii").split()[0]) != count:
        raise ValueError("Missing requests")


def main() -> None:
    """Store reference data separately from the issued text."""
    args = arguments(__doc__)
    work = folder(args.run, paired=args.paired)
    if not (work / "issued.txt").exists():
        raise ValueError("Issue the writer's choices first")
    articles = matched(args.sample) if args.paired else whole(args.sample)
    write(encode(articles), shards(args.sample), work, "truth")


if __name__ == "__main__":
    main()
