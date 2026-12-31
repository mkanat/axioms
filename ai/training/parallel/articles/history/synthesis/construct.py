"""Complete article openings and preserve both source positions and alternatives."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.align import anchors, intervals, replace
from ai.training.parallel.articles.history.run import FOLDER
from ai.training.parallel.articles.history.synthesis.project import (
    History,
    Join,
    after,
    backwards,
    match,
)
from ai.training.parallel.articles.origins import LIMIT, MAX_PREFIX
from ai.training.parallel.articles.propose import horizon

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row

WORK = FOLDER / "synthesis"


class Reading(NamedTuple):
    """Preserve the visible opening and the evidence for every choice."""

    page: str
    row: int
    start: Row
    winner: Join
    donors: tuple[int, ...]
    eligible: tuple[Row, ...]
    answers: dict[str, Row]

    @classmethod
    def read(cls, line: str) -> Reading:
        """Recover structured records from the predictions file."""
        page, row, start, winner, donors, eligible, answers = json.loads(line)
        return cls(
            page,
            row,
            tuple(start),
            Join(*winner),
            tuple(donors),
            tuple(map(tuple, eligible)),
            {k: tuple(v) for k, v in answers.items()},
        )


def assemble(h: History, j: Join, old: int, new: int) -> Row:
    """Continue through the new Collection, then resume the first donor."""
    extension = h.text[j.s][j.y + 1 : j.y + 1 + new]
    rest = after(h.text[j.a], j.x + 1 + old)
    return (extension + rest)[:LIMIT]


def literal(h: History, n: int, start: Row) -> tuple[Row, Row]:
    """Select a single donor by direct matching on the last Mass."""
    sites = h.sites(n, start[-1])
    votes = Counter(after(h.text[i], u + 1) for i, u in sites)

    def rank(site: tuple[int, int]) -> tuple[int, ...]:
        i, u = site
        prefix = backwards(start, len(start) - 1)
        prior = backwards(h.text[i], u)
        signed = sum(a == b for a, b in zip(prefix, prior, strict=False))
        return match(prefix, prior), votes[after(h.text[i], u + 1)], signed, i, -u

    i, u = max(sites, key=rank)
    old = h.text[i][max(0, u + 1 - MAX_PREFIX) : u + 1]
    tail = h.text[i][u + 1 :]
    pairs = set(intervals(old, start, anchors(old, start)))
    return after(tail, 0), horizon(replace(tail, pairs))


def predict(h: History, page: str, n: int, start: Row) -> Reading | None:
    """Compare candidate placements using only preceding rows and this prefix."""
    choices = list(h.joins(n, start))
    if not choices:
        return None
    strong = [j for j in choices if j.strong()]
    other = max(
        choices, key=lambda j: (j.prefix, j.left, -abs(j.u - j.v), *j.rank()[3:])
    )
    j = max(strong, key=Join.rank) if strong else other
    eligible = tuple(dict.fromkeys(assemble(h, c, c.u, c.v) for c in strong or choices))
    ids = {r for c in choices for r in (c.a, c.r, c.s)}
    ids.update(i for i, _ in h.sites(n, start[-1]))
    for x in {h.text[c.a][c.x] for c in choices}:
        ids.update(i for i, _ in h.sites(n, x))
    direct, reuse = literal(h, n, start)
    answers = {
        "old": after(h.text[j.a], j.x + 1),
        "new": after(h.text[j.s], j.y + 1),
        "direct": direct,
        "reuse": reuse,
        "one": assemble(h, j, 1, 1),
        "equal": assemble(h, j, j.u, j.u),
        "without": assemble(h, other, other.u, other.v),
        "join": assemble(h, j, j.u, j.v),
    }
    return Reading(page, n, start, j, tuple(sorted(ids)), eligible, answers)


def generate(split: str) -> None:
    """Consider every cut at positions 4 to 64, including the paragraph end."""
    pages = Articles(split)
    counts: Counter[str] = Counter()
    WORK.mkdir(exist_ok=True, parents=True)
    with (WORK / f"{split}.predictions").open("w", encoding="utf-8") as f:
        for i in range(len(pages)):
            page = pages.at(i)
            h = History()
            for n, text in enumerate(pages.paragraphs(page), page.first):
                row = tuple(text.split())
                cuts = range(4, min(MAX_PREFIX, len(row)) + 1)
                counts["cuts"] += len(cuts)
                for cut in cuts:
                    p = predict(h, page.page, n, row[:cut])
                    if p is not None:
                        counts["broad"] += 1
                        counts["strong"] += p.winner.strong()
                        f.write(
                            json.dumps(p, ensure_ascii=False, separators=(",", ":"))
                            + "\n"
                        )
                h.add(n, row)
            if i % 10000 == 9999:
                print(split, i + 1, counts, flush=True)
    print(split, len(pages), counts)


def readings(split: str) -> Iterator[Reading]:
    """Read all frozen predictions in paragraph and cut order."""
    with (WORK / f"{split}.predictions").open(encoding="utf-8") as f:
        for line in f:
            yield Reading.read(line)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    generate(cli.parse_args().split)
