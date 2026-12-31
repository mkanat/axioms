"""Issue every proposed revision before consulting any later prose for scoring."""

from __future__ import annotations

import argparse
import gzip
import json
from contextlib import ExitStack
from hashlib import sha256
from itertools import groupby, islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.revisions.reuse.background import (
    OUTPUT,
    Others,
    Pair,
    key,
    rows,
    split_name,
)
from ai.training.revisions.reuse.exchange import Passage, Shared, tokens
from ai.training.revisions.reuse.rules import Draft, Prior, draft
from ai.training.revisions.reuse.writer import Contrast, History, Offer, rewrite

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path


class Article(NamedTuple):
    """One lead and all subsequent old paragraphs. Row numbers are zero based."""

    head: Pair
    following: list[str]


class Written(NamedTuple):
    """For each old paragraph retain the adopted edits and the comparison edits."""

    article: Article
    proposals: dict[int, Draft]
    first_only: dict[int, str]


def packets(sample: str) -> Iterator[Article]:
    """Join unfiltered known introductions with all the later OLD text only."""
    name = split_name(sample)
    original = ROOT / "articles"
    heads = rows(sample, "leads")
    lead = next(heads, None)
    at = 0
    with (
        (original / f"{name}.pages").open(encoding="utf-8") as pages,
        (original / f"{name}.txt").open("rb") as text,
    ):
        for line in pages:
            pid, start, stop, _ = line.split("\t", 3)
            n = int(stop) - at
            if int(start) != at or n <= 0:
                raise ValueError("Broken page table")
            body = list(islice(text, n))
            if len(body) != n:
                raise ValueError("Broken text file")
            if lead is not None and at == lead.old:
                if (
                    int(pid) != lead.page
                    or tokens(body[0].decode()) != lead.passage.old
                ):
                    raise ValueError("Wrong lead")
                yield Article(lead, [s.decode().removesuffix("\n") for s in body[1:]])
                lead = next(heads, None)
            at += n
        if lead is not None or next(text, None) is not None:
            raise ValueError("Unmatched article")


def blind(article: Article, other: Others) -> Written:
    """Learn only the first change and write the rest without any further reveals."""
    writer = History()
    writer.learn(article.head.passage)
    proposals: dict[int, Draft] = {}
    if writer.support:
        for i, line in enumerate(article.following):
            response = draft(writer, tokens(line), other)
            if response.offers:
                proposals[i] = response
    return Written(article, proposals, {})


def ordered(sample: str) -> Iterator[list[Pair]]:
    """Retain a pair only when both coordinates follow every retained observation."""
    for _, group in groupby(rows(sample, "pairs"), key=lambda p: p.page):
        seen: list[Pair] = []
        for pair in group:
            if seen and pair.old <= seen[-1].old:
                raise ValueError("Incorrect input order")
            if not seen or pair.new > seen[-1].new:
                seen.append(pair)
        if len(seen) > 1:
            yield seen


def learning(group: list[Pair], other: Others) -> Written:
    """In the conditional task reveal each assigned new paragraph after writing it."""
    head = group[0]
    fixed = History()
    fixed.learn(head.passage)
    writer = History()
    writer.learn(head.passage)
    proposals: dict[int, Draft] = {}
    first_only: dict[int, str] = {}
    following = []
    for i, pair in enumerate(group[1:]):
        old = pair.passage.old
        following.append(key(old))
        response = draft(writer, old, other)
        if response.offers:
            proposals[i] = response
            original = draft(fixed, old, other)
            if original.offers:
                first_only[i] = key(
                    rewrite(old, original.offers, original.assignments["signed"])
                )
        writer.learn(pair.passage)
    return Written(Article(head, following), proposals, first_only)


def source(sample: str, *, paired: bool, other: Others) -> Iterator[Written]:
    """Keep sources disjoint, reserving training articles for the blind task."""
    if paired:
        if sample == "reserve":
            raise ValueError("Reserve is for the blind comparison only")
        for group in ordered(sample):
            yield learning(group, other)
    else:
        for article in packets(sample):
            yield blind(article, other)


def decode(line: bytes) -> Written:
    """Reconstruct the frozen decisions without invoking a writer."""
    (record, body), annotations, first_only = json.loads(line)
    old, new = record[-1]
    head = Pair(
        record[0], record[1], record[2], record[3], Passage(tuple(old), tuple(new))
    )
    proposals = {}
    for i, (sites, priors, assignments) in annotations.items():
        offers = [
            Offer(
                a[0],
                tuple(a[1]),
                tuple(a[2]),
                tuple(a[3]),
                tuple(a[4]),
                a[5],
                a[6],
                a[7],
                a[8],
                a[9],
                a[10],
                a[11],
                a[12],
                Shared(*a[13]),
                a[14],
                a[15],
                a[16],
                Contrast(*a[17]),
            )
            for a in sites
        ]
        independent = [Prior(n, t, tuple(y)) for n, t, y in priors]
        replies = {
            k: tuple(tuple(x) for x in choices) for k, choices in assignments.items()
        }
        proposals[int(i)] = Draft(offers, independent, replies)
    return Written(
        Article(head, body), proposals, {int(i): s for i, s in first_only.items()}
    )


def folder(sample: str, *, paired: bool) -> Path:
    """Keep each experiment and partition separate."""
    return OUTPUT / (sample + (".paired" if paired else ".blind"))


def shards(sample: str) -> int:
    """Limit memory during the later join, independent of page text."""
    return 32 if sample == "reserve" else 4


def write(lines: Iterable[tuple[int, bytes]], n: int, dest: Path, stem: str) -> None:
    """Write complete records and checksum their uncompressed bytes in source order."""
    dest.mkdir(parents=True, exist_ok=True)
    h = sha256()
    checks = [sha256() for _ in range(n)]
    count = 0
    with ExitStack() as stack:
        files = [
            stack.enter_context(
                gzip.GzipFile(
                    filename=dest / f"{stem}.{k}.gz",
                    mode="wb",
                    compresslevel=1,
                    mtime=0,
                )
            )
            for k in range(n)
        ]
        for page, b in lines:
            if not b.endswith(b"\n"):
                raise ValueError("Incomplete row")
            h.update(b)
            files[page % n].write(b)
            checks[page % n].update(b)
            count += 1
    (dest / (stem + ".checks")).write_text(
        "".join(c.hexdigest() + "\n" for c in checks), encoding="ascii"
    )
    signature = f"{count} pages {h.hexdigest()}"
    print(signature)
    (dest / (stem + ".txt")).write_text(signature + "\n", encoding="ascii")


def verified(work: Path, stem: str, k: int) -> Iterator[bytes]:
    """Confirm all uncompressed bytes of one shard against the writing pass."""
    checksum = (work / (stem + ".checks")).read_text(encoding="ascii").splitlines()[k]
    actual = sha256()
    with gzip.open(work / f"{stem}.{k}.gz", "rb") as stream:
        for line in stream:
            actual.update(line)
            yield line
    if actual.hexdigest() != checksum:
        raise ValueError(f"Changed content in {stem}, piece {k}")


def submit(documents: Iterable[Written]) -> Iterator[tuple[int, bytes]]:
    """Preserve sparse assignments. Without an entry the whole row is retained."""
    for record in documents:
        yield (
            record.article.head.page,
            (
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            ).encode(),
        )


def arguments(description: str | None) -> argparse.Namespace:
    """Select an evaluation partition and the optional conditional comparison."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("sample", choices=("dev", "test", "reserve"))
    parser.add_argument("--paired", action="store_true")
    parser.add_argument(
        "--pilot",
        action="store_true",
        help="Development only, without the background table",
    )
    args = parser.parse_args()
    if args.pilot and args.sample != "dev":
        parser.error("Pilot is for development only")
    if args.paired and args.sample == "reserve":
        parser.error("Reserve uses the blind task")
    args.run = "pilot" if args.pilot else args.sample
    return args


def main() -> None:
    """Record all replies independently of the outcome reader."""
    args = arguments(__doc__)
    background = Others(None) if args.pilot else Others()
    documents = source(args.sample, paired=args.paired, other=background)
    write(
        submit(documents),
        shards(args.sample),
        folder(args.run, paired=args.paired),
        "issued",
    )


if __name__ == "__main__":
    main()
