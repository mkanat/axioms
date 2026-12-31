"""Check whether exchanging one X accounts for a long correct continuation."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles, mapped
from ai.training.recurrence.ledger import DATA, SOURCE, clean, load, numbers, records
from ai.training.recurrence.reopen.chain import CLOSE, NAMES, OUT, SIZES, pages
from ai.training.recurrence.reopen.report import HERE
from ai.training.recurrence.structure.collect import Pattern
from ai.training.recurrence.structure.search import run_part

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.openings import Vocab
    from ai.training.recurrence.structure.search import Marks


class Donors:
    """Use the first actual vote for this decision, with the donor's original width."""

    def __init__(self, index: Path = SOURCE / "index", data: Path = DATA) -> None:
        """Load the same occurrences and positions that cast the votes."""
        self.sites = memoryview(mapped(data / "sites")).cast("I")
        self.starts = memoryview(mapped(index / "starts")).cast("I")
        self.text = memoryview(mapped(index / "text")).cast("I")

    def contains(self, site: int, offset: int, left: Seq, right: Seq) -> bool:
        """Check the *whole* run on the left and right of the actual return."""
        row, cut, width, h = self.sites[4 * site : 4 * site + 4]
        start = self.starts[row]
        stop = self.starts[row + 1] - 1
        x = start + cut + h
        y = x + width
        if offset != h or self.text[start : start + width] != self.text[x:y]:
            raise ValueError("Recorded donor has no such return")
        return (
            x - len(left) >= start
            and y + len(right) <= stop
            and tuple(self.text[x - len(left) : x]) == left
            and tuple(self.text[y : y + len(right)]) == right
        )


class Hit(NamedTuple):
    """One exact reply absent from training with at least one copied position."""

    row: int
    cut: int
    k: int
    arm: int
    reason: str
    at: int = 0
    donor: bool = False
    pattern: Pattern | None = None


def requests(
    split: str,
) -> tuple[dict[int, list[tuple[int, int, int]]], dict[tuple[int, int], Seq]]:
    """Attach the original first supporting occurrences to each query."""
    queries: dict[int, list[tuple[int, int, int]]] = defaultdict(list)
    with (OUT / f"{split}.new_replies").open(encoding="ascii") as source:
        for s in source:
            if s.startswith("exact "):
                r, q, k, _, *arms = numbers(s[6:])
                queries[r].extend((q, k, i) for i in arms if i % 2)
    sites: dict[tuple[int, int], Seq] = {}
    for m, n in zip(
        records(DATA / f"{split}.tsv"), records(CLOSE / f"{split}.nearest"), strict=True
    ):
        r = int(m["row"])
        if r in queries:
            sites[(r, int(m["cut"]))] = (
                int(m["w"]),
                numbers(m["move_vote"])[2],
                numbers(m["step_vote"])[2],
                int(n["chosen"]),
            )
    return queries, sites


def hits(v: Vocab, split: str) -> list[Hit]:
    """Require one complete transfer from the original opening for the comparison."""
    queries, sites = requests(split)
    donors = Donors()
    result = []
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as source:
        for page, s in zip(pages(split), source, strict=True):
            r = page[0].row
            if r not in queries:
                continue
            line = tuple(v.encode(s))
            for q, k, i in queries[r]:
                d = SIZES[i]
                copied = [
                    (j, h)
                    for j in range(0, k, d)
                    if (h := page[q - 1 + j].offsets[i // 2]) < d
                ]
                if not copied:
                    continue
                if len(copied) > 1:
                    result.append(Hit(r, q, k, i, "multiple"))
                    continue
                j, h = copied[0]
                w, *ids = sites[(r, q + j)]
                if h + w > d or q < w:
                    result.append(
                        Hit(r, q, k, i, "partial" if h + w > d else "later_opening")
                    )
                    continue
                at = q + j + h
                if line[at : at + w] != line[:w]:
                    raise ValueError("Wrong X")
                p = Pattern(line[:w], line[w:at], line[at + w : q + k], w)
                present = donors.contains(ids[i // 2], h, line[q:at], p.tail)
                result.append(Hit(r, q, k, i, "complete", at, present, p))
    return result


def run(split: str) -> None:
    """Check all paragraphs for the whole opening and continuation with one exchange."""
    v = load(split)
    examples = hits(v, split)
    seen: dict[Pattern, Marks] = {e.pattern: {} for e in examples if e.pattern}
    train = Articles("train")
    for part in shards():
        run_part(Index(part.directory), part.first, train.rows, v.words, seen.items())
        print(
            part.name, len(seen), sum("whole" in m for m in seen.values()), flush=True
        )
    clear = clean(split)
    totals: dict[tuple[str, int, int], Counter[str]] = defaultdict(Counter)
    events: dict[tuple[str, int, int], set[tuple[int, int, int]]] = defaultdict(set)
    for e in examples:
        for panel in ("all", "clear") if e.row in clear else ("all",):
            key = panel, e.k, e.arm
            c = totals[key]
            c["new_with_X"] += 1
            c[e.reason] += 1
            if e.pattern:
                m = seen[e.pattern]
                if "same" in m:
                    raise ValueError("Spelling appeared in training")
                c["donor"] += e.donor
                c["whole"] += "whole" in m
                c["lead"] += "lead" in m
                c["both"] += e.donor and "whole" in m
                events[key].add((e.row, e.at, len(e.pattern.x)))
    for item in records(HERE / f"{split}.prior.tsv"):
        i = NAMES.index(item["writer"])
        if i % 2 and item["panel"] in {"exact", "clear"}:
            panel = "all" if item["panel"] == "exact" else "clear"
            if totals[(panel, int(item["k"]), i)]["new_with_X"] != int(
                item["new_with_X"]
            ):
                raise ValueError("Inconsistent copy count")
    fields = [
        "new_with_X",
        "multiple",
        "partial",
        "later_opening",
        "complete",
        "donor",
        "whole",
        "lead",
        "both",
    ]
    with (HERE / f"{split}.exchange.tsv").open("w", encoding="ascii") as out:
        print("panel", "k", "writer", *fields, "events", sep="\t", file=out)
        for key, c in sorted(totals.items()):
            panel, k, i = key
            print(
                panel,
                k,
                NAMES[i],
                *(c[f] for f in fields),
                len(events[key]),
                sep="\t",
                file=out,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
