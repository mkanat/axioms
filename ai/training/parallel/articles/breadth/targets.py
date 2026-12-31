"""Recheck visible coverage and obtain reference data only after construction."""

from __future__ import annotations

import argparse
import json
import tempfile
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles import overlap
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.breadth.fixed import saved
from ai.training.parallel.articles.breadth.literal import CUT, DATA
from ai.training.parallel.articles.origins import HISTORY, LIMIT, MAX_PREFIX, SUFFIX
from ai.training.parallel.articles.propose import horizon
from ai.training.parallel.articles.words.run import alphabetic, scan, verify

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.breadth.fixed import Opening


class Target(NamedTuple):
    """Retain an answer, exclusion status and any remaining global novelty query."""

    row: int
    answer: Row
    screened: bool
    lead: bool
    query: str
    long_rows: bool

    @classmethod
    def restore(cls, line: str) -> Target:
        """Read the after-the-fact record for one cut."""
        row, answer, screened, lead, query, long_rows = json.loads(line)
        return cls(row, tuple(answer), screened, lead, query, long_rows)


def targets(split: str) -> Iterator[Target]:
    """Keep answer files inaccessible to all three forecast stages."""
    with (DATA / f"{split}.targets").open(encoding="utf-8") as f:
        for line in f:
            yield Target.restore(line)


def support(prefix: Row, prior: Row) -> bool:
    """Independently count ordered hits while keeping the final positions fixed."""
    size = max(len(prefix), len(prior))
    if size > 2 * min(len(prior), len(prefix)):
        return False
    cells = [0] * (len(prefix) - SUFFIX + 1)
    for x in prior[:-SUFFIX]:
        prev = 0
        for j, y in enumerate(prefix[:-SUFFIX], 1):
            cells[j], prev = max(cells[j], cells[j - 1], prev + (x == y)), cells[j]
    n = cells[-1] + SUFFIX
    return n >= 5 and 2 * n >= size


def verify_route(p: Opening, earlier: dict[int, Row], indexed: dict[int, str]) -> None:
    """Find donors independently by matching the delimited string anywhere."""
    key = " " + " ".join(p.start[-SUFFIX:]) + " "
    eligible = [i for i, row in indexed.items() if key in row]
    if not p.choice:
        if eligible:
            raise ValueError("Unrecorded donor")
        return
    if tuple(eligible) != p.choice.sources:
        raise ValueError("Different earlier rows")
    ordered = False
    recurs = False
    for i in eligible:
        row = earlier[i]
        for u in range(4, min(len(row), MAX_PREFIX) + 1):
            if row[u - SUFFIX : u] != p.start[-SUFFIX:] or not support(
                p.start, row[:u]
            ):
                continue
            ordered = True
            repeated = (
                set(row[u : u + LIMIT])
                .intersection(row[: u - SUFFIX])
                .difference(p.start)
            )
            recurs |= any(t.isalpha() for t in repeated)
    if (ordered, recurs) != (p.choice.ordered, p.choice.recurs):
        raise ValueError("Different activation rule")


def fresh(p: Opening, answer: Row, history: list[str]) -> str:
    """Compare lexical runs with the visible prefix and every previous row individually."""
    if p.choice is None:
        return ""
    text = alphabetic(" ".join(answer))
    if " " not in text:
        return ""
    term = " " + text + " "
    if term in " " + alphabetic(" ".join(p.start)) + " " or any(
        term in row for row in history
    ):
        return ""
    return text


def inspect(split: str) -> Iterator[Target]:
    """Replay every paragraph, including pages and cuts without donors."""
    predictions = iter(saved(split))
    articles = Articles(split)
    blocked = {
        r
        for r, m in overlap.read(overlap.OUT / f"{split}.tsv")
        if m.whole or m.width >= overlap.LIMIT
    }
    for i in range(len(articles)):
        page = articles.at(i)
        earlier: dict[int, Row] = {}
        indexed: dict[int, str] = {}
        history: list[str] = []
        for j, line in enumerate(articles.paragraphs(page), page.first):
            row = tuple(line.split())
            if len(row) >= CUT:
                entry = next(predictions)
                if (entry.page, entry.row, entry.start) != (page.page, j, row[:CUT]):
                    raise ValueError("Missing or mismatched opening")
                verify_route(entry, earlier, indexed)
                sources = entry.choice.sources if entry.choice else ()
                clear = blocked.isdisjoint((j, *sources))
                reference = tuple(w.casefold() for w in horizon(row[CUT:]))
                yield Target(
                    j,
                    reference,
                    clear,
                    j == page.first,
                    fresh(entry, reference, history),
                    len(row) >= overlap.LIMIT
                    and all(len(earlier[n]) >= overlap.LIMIT for n in sources),
                )
            earlier[j] = row
            earlier.pop(j - HISTORY, None)
            indexed[j] = " " + " ".join(row[1:MAX_PREFIX]) + " "
            indexed.pop(j - HISTORY, None)
            history.append(" " + alphabetic(line) + " ")
    if next(predictions, None) is not None:
        raise ValueError("Extra predictions")


def write(split: str) -> None:
    """Generate the outcomes and coverage counts before checking novelty."""
    counts = Counter()
    with (DATA / f"{split}.targets").open("w", encoding="utf-8") as f:
        for item in inspect(split):
            counts["cuts"] += 1
            counts["first"] += item.lead
            counts["screened"] += item.screened
            counts["queries"] += bool(item.query)
            f.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(split, counts, flush=True)


def novelty(split: str) -> None:
    """Scan all training paragraphs and directly inspect every recorded hit."""
    terms = sorted({item.query for item in targets(split) if item.query})
    with tempfile.TemporaryDirectory(dir=DATA) as temporary:
        path = scan(terms, shards(), Path(temporary))
        verify(terms, path, Articles("train"))
        with (
            path.open(encoding="ascii") as sources,
            (DATA / f"{split}.words").open("w", encoding="utf-8") as f,
        ):
            for term, answer in zip(terms, sources, strict=True):
                print(term, int(answer), sep="\t", file=f)


def known(split: str) -> dict[str, bool]:
    """Remember whether a lexical sequence occurred anywhere in training."""
    with (DATA / f"{split}.words").open(encoding="utf-8") as f:
        return {line.split("\t")[0]: int(line.split("\t")[1]) >= 0 for line in f}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    cli.add_argument("--novelty", action="store_true")
    args = cli.parse_args()
    if args.novelty:
        novelty(args.split)
    else:
        write(args.split)
