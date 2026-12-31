"""Check sparse evidence by scanning the full training text without postings."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.literal.audit import count
from ai.training.prose.literal.check_scores import reply
from ai.training.prose.literal.confirm import tool
from ai.training.prose.literal.repeated import view

if TYPE_CHECKING:
    from ai.training.prose.literal.audit import Reply, Words

LIMIT = 8192


class Ballot(NamedTuple):
    """Reference vote and both secondary orders."""

    basic: Reply
    ties: tuple[int, int]


@dataclass
class Reader:
    """Use raw article boundaries and actual spellings for all decisions."""

    train: memoryview[int]
    starts: memoryview[int]
    pages: memoryview[int]
    text: memoryview[int]
    one: memoryview[int]
    three: memoryview[int]
    extra: memoryview[int]

    def tally(
        self, pages: dict[int, int], widths: dict[int, int], width: int
    ) -> Ballot:
        """Recount all votes at a single width, keeping physical order in ties."""
        posts = tuple(p for p, w in widths.items() if w >= width)
        articles = len({pages[p] for p in posts})
        values = {p: reply(self.train, p) for p in posts}
        whole = Counter(values.values())
        first = Counter(x[0] for x in values.values())
        a = max(posts, key=lambda p: (whole[values[p]], first[values[p][0]]))
        b = max(posts, key=lambda p: (first[values[p][0]], whole[values[p]]))
        return Ballot(count(self.train, posts, width, articles), (a, b))

    def check(self, i: int, p: int, pages: dict[int, int]) -> None:
        """Rebuild each support condition independently of the chosen origins."""
        widths: dict[int, int] = {}
        maxima: dict[int, int] = {}
        for q, page in pages.items():
            width = 3
            while (
                self.text[p - width] and self.train[q - width] == self.text[p - width]
            ):
                width += 1
            widths[q] = width
            maxima[page] = max(maxima.get(page, 0), width)
        a, b, c = sorted(maxima.values(), reverse=True)[:3]
        d = sorted(widths.values(), reverse=True)[2]
        ballots = {w: self.tally(pages, widths, w) for w in {a, b, c, d}}
        if (
            tuple(self.one[8 * i : 8 * i + 8]) != ballots[a].basic
            or tuple(self.three[8 * i : 8 * i + 8]) != ballots[c].basic
        ):
            raise ValueError(("Primary disagreement", i))
        controls = [*ballots[a].ties, *ballots[c].ties]
        for w in (b, d):
            r = ballots[w].basic
            controls.extend((w, r.whole, r.column))
        if list(self.extra[i * 10 : i * 10 + 10]) != controls:
            raise ValueError(("Control disagreement", i))


def read(base: Path, split: str) -> Reader:
    """Map only the raw text, page metadata and ledgers to check."""
    train = base / "links" / "index"
    root = base / "prose"
    out = root / "literal"
    return Reader(
        view(train / "text"),
        view(train / "starts"),
        view(root / "train" / "pages"),
        view(root / split / "text"),
        view(out / f"{split}.one"),
        view(out / f"{split}.three"),
        view(out / f"{split}.extra"),
    )


def run(base: Path, split: str, step: int) -> None:
    """Sample by physical prompt number before asking for support."""
    data = read(base, split)
    starts = view(base / "prose" / split / "starts")
    groups: dict[Words, list[tuple[int, int]]] = defaultdict(list)
    for r, start in enumerate(starts[:-1]):
        lo = start - r
        for i in range(lo + (-lo) % step, starts[r + 1] - r - 3, step):
            p = i + r + 2
            groups[tuple(data.text[p - 2 : p + 1])].append((i, p))
    done = large = few = sites = 0
    with tempfile.TemporaryDirectory(dir=base / "prose" / "literal") as temp:
        folder = Path(temp)
        wanted = folder / "triples"
        found = folder / "found"
        wanted.write_bytes(
            array("I", (x for triple in groups for x in triple)).tobytes()
        )
        subprocess.run(
            [
                tool(folder, "sample"),
                base / "links" / "index" / "text",
                wanted,
                found,
                str(LIMIT),
            ],
            check=True,
        )
        candidates = view(found)
        k = 0
        for queries in groups.values():
            n = candidates[k]
            k += 1
            if n > LIMIT:
                large += len(queries)
                continue
            pages = {
                q: data.pages[bisect_right(data.starts, q) - 1]
                for q in candidates[k : k + n]
            }
            k += n
            if len(set(pages.values())) < 3:
                few += len(queries)
                continue
            for i, p in queries:
                data.check(i, p, pages)
                done += 1
                sites += n
        if k != len(candidates) or not done:
            raise ValueError("Incomplete direct sample")
    print(
        split,
        "step",
        step,
        "wide groups skipped",
        large,
        "few pages",
        few,
        "checked",
        done,
        "sites",
        sites,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(
        ROOT / "prose" / "pilot" if args.pilot else ROOT,
        args.split,
        17 if args.pilot else 4099,
    )
