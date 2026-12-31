"""Use six visible paragraphs without conditioning on any later pairing."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from hashlib import sha256
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.background import Others, key
from ai.training.revisions.reuse.exchange import Passage, tokens
from ai.training.revisions.reuse.issue import decode, folder, shards, verified, write
from ai.training.revisions.reuse.measure import Match, Total
from ai.training.revisions.reuse.reveal import Outcome, joined
from ai.training.revisions.reuse.rules import draft
from ai.training.revisions.reuse.score import table
from ai.training.revisions.reuse.writer import History, rewrite

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.reuse.exchange import Words
    from ai.training.revisions.reuse.issue import Article
    from ai.training.revisions.reuse.measure import Edits

LENGTH = 6
WRITERS = ("first", "ordinal", "aligned")
METHODS = ("signed", "repeated", "extend")


def _unique(rows: list[Words]) -> dict[Words, tuple[int, int]]:
    """Find every triple with just one occurrence in this visible prefix."""
    out: dict[Words, tuple[int, int]] = {}
    for r, row in enumerate(rows):
        for i in range(len(row) - 2):
            x = row[i : i + 3]
            out[x] = (-1, -1) if x in out else (r, i)
    return {x: at for x, at in out.items() if at[0] >= 0}


def twice(pairs: list[tuple[int, int]]) -> bool:
    """At least two disjoint triples occur in the same order."""
    first = 0
    earliest = None
    for i, j in pairs:
        while pairs[first][0] + 3 <= i:
            z = pairs[first][1]
            if earliest is None or z < earliest:
                earliest = z
            first += 1
        if earliest is not None and earliest + 3 <= j:
            return True
    return False


def alignment(old: list[Words], new: list[Words]) -> list[tuple[int, int]]:
    """Keep the lead, then mutually strongest pairs in increasing order."""
    here = _unique(old)
    there = _unique(new)
    groups: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
    for x, (r, i) in here.items():
        if r and x in there:
            s, j = there[x]
            if s:
                groups[(r, s)].append((i, j))
    support = {pair: len(data) for pair, data in groups.items() if twice(data)}
    retained = [(0, 0)]
    for (r, s), n in sorted(support.items()):
        if s <= retained[-1][1]:
            continue
        if all(
            k < n or (a, b) == (r, s)
            for (a, b), k in support.items()
            if r == a or s == b
        ):
            retained.append((r, s))
    return retained


class Decisions(NamedTuple):
    """All comparisons use the same unfiltered old suffix."""

    page: int
    anchors: list[tuple[int, int]]
    edits: dict[str, Edits]


def propose(
    old: list[Words], new: list[Words], body: list[str]
) -> tuple[list[tuple[int, int]], dict[str, Edits]]:
    """No new paragraph beyond the six is an input to any decision."""
    if len(old) != LENGTH or len(new) != LENGTH:
        raise ValueError("Both versions require six exposed rows")
    pairs = alignment(old, new)
    editors = {name: History() for name in WRITERS}
    editors["first"].learn(Passage(old[0], new[0]))
    for x, y in zip(old, new, strict=True):
        editors["ordinal"].learn(Passage(x, y))
    for i, j in pairs:
        editors["aligned"].learn(Passage(old[i], new[j]))
    proposals: dict[str, Edits] = {f"{w}_{m}": {} for w in WRITERS for m in METHODS}
    empty = Others(None)
    if any(editor.support for editor in editors.values()):
        for i, line in enumerate(body):
            source = tokens(line)
            for w, writer in editors.items():
                reply = draft(writer, source, empty)
                if not reply.offers:
                    continue
                for m in METHODS:
                    result = key(rewrite(source, reply.offers, reply.assignments[m]))
                    if result != line:
                        proposals[f"{w}_{m}"][i] = result
    return pairs, proposals


def visible(article: Article, new: list[str]) -> Decisions:
    """Extract old exposures and old targets from the previous unfiltered task."""
    if key(article.head.passage.new) != new[0]:
        raise ValueError("Inconsistent head")
    earlier = [
        article.head.passage.old,
        *(tokens(s) for s in article.following[: LENGTH - 1]),
    ]
    pairs, edits = propose(
        earlier, list(map(tokens, new)), article.following[LENGTH - 1 :]
    )
    return Decisions(article.head.page, pairs, edits)


def expose(work: Path, n: int) -> Iterator[tuple[int, bytes]]:
    """Publish the allowed observations without recording hidden lengths."""
    for k in range(n):
        for line in verified(work, "truth", k):
            record = Outcome(*json.loads(line))
            prefix = [record.lead, *islice(record.body, LENGTH - 1)]
            if len(prefix) == LENGTH:
                yield (
                    record.page,
                    (
                        json.dumps((record.page, prefix), ensure_ascii=False) + "\n"
                    ).encode(),
                )


def issue(work: Path, n: int) -> Iterator[tuple[int, bytes]]:
    """Consume only allowed exposures, plus old articles and the earlier visible lead."""
    for k in range(n):
        known: dict[int, list[str]] = dict(
            json.loads(line) for line in verified(work, "visible", k)
        )
        for line in verified(work, "issued", k):
            article = decode(line).article
            page = article.head.page
            if len(article.following) >= LENGTH - 1 and page in known:
                response = visible(article, known[page])
                yield (
                    page,
                    (json.dumps(response, ensure_ascii=False) + "\n").encode(),
                )


def read(work: Path, n: int) -> Iterator[Decisions]:
    """Verify the complete byte record from the writing step."""
    count = 0
    h = sha256()
    for k in range(n):
        for line in verified(work, "depth", k):
            count += 1
            h.update(line)
            page, anchors, edits = json.loads(line)
            yield Decisions(
                page,
                anchors,
                {
                    name: {int(r): s for r, s in changes.items()}
                    for name, changes in edits.items()
                },
            )
    if f"{count} pages {h.hexdigest()}\n" != (work / "depth.txt").read_text(
        encoding="ascii"
    ):
        raise ValueError("Prediction record changed")


def eligible(work: Path, n: int) -> Iterator[tuple[Article, Outcome]]:
    """Eligibility requires only the two prefixes. Zero later rows are allowed."""
    for record, outcome in joined(work, n, paired=False):
        if (
            len(record.article.following) >= LENGTH - 1
            and len(outcome.body) >= LENGTH - 1
        ):
            yield record.article, outcome


def score(work: Path, n: int) -> None:
    """Compare on the identical suffix, including controls for paragraph order."""
    full: dict[str, Total] = defaultdict(Total)
    for (article, target), written in zip(
        eligible(work, n), read(work, n), strict=True
    ):
        if article.head.page != written.page:
            raise ValueError("Mismatched decisions")
        match = Match(
            article.following[LENGTH - 1 :], target.body[LENGTH - 1 :], paired=False
        )
        counts = {k: match.score(edits) for k, edits in written.edits.items()}
        for period in ("all", target.period):
            report = full[period]
            report.stats.update(
                pages=1,
                old=len(match.old),
                target=len(match.truth),
                copy=match.copy,
                aligned=len(written.anchors),
            )
            for label, c in counts.items():
                edits = written.edits[label]
                if edits:
                    report.method(label, c, len(edits))
                main = counts["aligned_extend"].net
                report.pages[label].update(up=int(c.net > main), down=int(c.net < main))
    table(
        work / "depth.tsv",
        "period rule pages old new pairings copy changed gains losses up down best worst above below",
        (
            (
                period,
                label,
                *(obj.stats[k] for k in ("pages", "old", "target", "aligned", "copy")),
                *(
                    obj.methods[label][k]
                    for k in (
                        "changed",
                        "gains",
                        "losses",
                        "up",
                        "down",
                        "best",
                        "worst",
                    )
                ),
                pages["up"],
                pages["down"],
            )
            for period, obj in sorted(full.items())
            for label, pages in sorted(obj.pages.items())
        ),
    )


def main() -> None:
    """Publish the visible observation file, write, then measure in separate calls."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=("dev", "pilot", "test", "reserve"))
    parser.add_argument("action", choices=("expose", "issue", "score"))
    args = parser.parse_args()
    work = folder(args.sample, paired=False)
    n = shards(args.sample)
    if args.action == "score":
        score(work, n)
    elif args.action == "expose":
        write(expose(work, n), n, work, "visible")
    else:
        write(issue(work, n), n, work, "depth")


if __name__ == "__main__":
    main()
