"""Inspect the first qualifying pair of whole decisions and a nearby failure."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.combined.chains.run import parse, records
from ai.training.prose.combined.chains.verify import Replay

if TYPE_CHECKING:
    from ai.training.prose.combined.chains.run import Case
    from ai.training.prose.live.names import Words

WRITER = "combined_whole_6"


@dataclass(slots=True)
class Group:
    """Count all qualifying opportunities and preserve the first for inspection."""

    first: int | None = None
    hits: int = 0
    articles: int = 0
    disjoint: int = 0
    last: int = -1
    boundary: int = 0

    def add(self, n: int, page: int) -> None:
        """Take the earliest available twelve for the disjoint count."""
        if self.first is None:
            self.first = n
        self.hits += 1
        self.articles += page != self.last
        self.last = page
        if n >= self.boundary:
            self.disjoint += 1
            self.boundary = n + 12


def choices(case: Case, replay: Replay) -> dict[str, Group]:
    """Select the illustration and the two explicit fallback sets before reading words."""
    ref = replay.ref
    minimal = {
        int(r["number"])
        for r in records(case.out / "piece_rows.tsv")
        if r["h"] == "12" and not any(int(r[k]) for k in ("T", "E", "P"))
    }
    letters = (case.text / "letters").read_bytes()
    groups = {key: Group() for key in ("both", "either", "new")}
    for r in records(case.out / "cases.tsv"):
        if r["voice"] != "whole":
            continue
        n = int(r["number"])
        start = ref.locate(n)
        page = ref.pages[start.row]
        groups["new"].add(n, page)
        if n not in minimal or r["clear"] != "1":
            continue
        if sum(letters[x] for x in ref.future(start)[:12]) < 10:
            continue
        groups["either"].add(n, page)
        if r["history"] == "3":
            groups["both"].add(n, page)
    return groups


def nearby(replay: Replay, n: int) -> int | None:
    """Prefer the nearest first-block success which misses somewhere in its second."""
    ref = replay.ref
    start = ref.locate(n)
    lo, stop = ref.cuts[start.row : start.row + 2]
    partial = None
    for p in sorted(range(lo, stop - 12), key=lambda x: (abs(x - n), x)):
        other = ref.locate(p)
        match = replay.score(other, WRITER, ref.future(other))
        if 6 <= match.real < 12:
            return p
        if partial is None and match.real < 6:
            partial = p
    return partial


def summary(case: Case, destination: Path) -> None:
    """Publish only the counts and request numbers, with attached source revision."""
    replay = Replay(case)
    groups = choices(case, replay)
    with (
        Paragraphs(case.split) as book,
        destination.open("w", encoding="utf-8", newline="") as output,
    ):
        table = csv.writer(output, delimiter="\t", lineterminator="\n")
        table.writerow(
            ("screen", "hits", "articles", "disjoint", "example", "miss", "revision")
        )
        selected = False
        for key, group in groups.items():
            first, miss, revision = "-", "-", "-"
            if not selected and group.first is not None:
                selected = True
                start = replay.ref.locate(group.first)
                first = str(start.n)
                page = book.by_row(start.row)
                revision = str(page.revision)
                other = nearby(replay, start.n)
                if other is not None:
                    miss = str(other)
            table.writerow(
                (key, group.hits, group.articles, group.disjoint, first, miss, revision)
            )


def inspect(case: Case, replay: Replay, n: int) -> list[tuple[str, Words]]:
    """Compare recorded alternatives only at successful combined openings."""
    source = Path(__file__).parent.parent / "rule.hpp"
    labels = source.read_text(encoding="utf-8").split("array labels{")[1].split("}")[0]
    names = re.findall(r'"([a-z_]+)"', labels)
    selected = mapped(case.table("combined", "six.decisions"))
    here = replay.ref.locate(n)
    result = [(f"Request {n}, last visible", replay.ref.prefix(here)[-18:])]
    for turn in range(3):
        author = replay.ref.future(here)[:6]
        issued = replay.answer(here, "combined", "whole")
        result.extend(
            (
                (f"Turn {turn + 1} author", author),
                ("  combined from " + names[selected[here.n]], issued),
            )
        )
        for method in ("history", "one"):
            result.append(
                ("  alternative " + method, replay.answer(here, method, "whole"))
            )
        if len(issued) != 6 or issued != author or not issued[-1]:
            break
        here = replay.ref.locate(here.n + 6)
    return result


def show(case: Case) -> None:
    """Read only local article text and already sealed replies."""
    replay = Replay(case)
    groups = choices(case, replay)
    n = next((g.first for g in groups.values() if g.first is not None), None)
    if n is None:
        print("No qualifying twelve")
        return
    with Paragraphs(case.split) as book:
        page = book.by_row(replay.ref.locate(n).row)
        print(page.title, page.url, page.revision_url, sep="\n")
    print("Wikipedia contributors, CC BY-SA 4.0, case-folded positions")
    print("https://creativecommons.org/licenses/by-sa/4.0/")
    lines = inspect(case, replay, n)
    m = nearby(replay, n)
    if m is not None:
        lines.extend(inspect(case, replay, m))
    needed = {i for _, words in lines for i in words}
    with (
        (case.training / "words").open(encoding="utf-8") as known,
        (case.text / "new").open(encoding="utf-8") as new,
    ):
        spellings = {
            i: line.rstrip("\n")
            for i, line in enumerate(chain(known, new))
            if i in needed
        }
    spellings[0] = "<End>"
    for label, words in lines:
        print(label, " ".join(spellings[w] for w in words) or "<abstain>", sep="\t")


if __name__ == "__main__":
    show(parse(__doc__))
