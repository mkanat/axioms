"""Recount the two sources directly in Python, independently of the sorted files."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.collect import positions
from ai.training.initials.controls import marked
from ai.training.initials.inventory import following
from ai.training.initials.realign.inverse import prefix
from ai.training.initials.realign.paths import portion
from ai.training.initials.realign.transfer.columns.prepare import HERE, SOURCES, marks
from ai.training.initials.realign.transfer.columns.write import counts
from ai.training.initials.scan import examples
from ai.training.initials.write import Choice, load

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.scan import Example

type Key = tuple[str, str]


class Cell(NamedTuple):
    """Accumulate independent first, pair and alignment histograms."""

    first: Counter[str]
    pair: Counter[str]
    masks: Counter[str]

    def add(self, e: Example) -> None:
        """Include End and missing form reactions exactly as in the primary writer."""
        self.first[following(e.later, 1)] += 1
        self.pair[following(e.later, 2)] += 1
        path = positions(e.prior, e.answer())
        if path:
            self.masks[path] += 1


def keys(prior: Words, skip: set[str]) -> Iterator[str]:
    """Compare every sign column and literal ending eligible for these prompts."""
    yield "R" + marked(prior, skip)
    if prior and prefix(prior[-1]):
        for n in (1, 2, 3):
            yield str(n) + " ".join(prior[-n:])


def sample(signs: dict[str, set[str]]) -> dict[Key, Cell]:
    """Select every 10007th query and the first differing pair from each source."""
    result: dict[Key, Cell] = {}
    first = set()
    with (
        (HERE / "prompts.tsv").open(encoding="utf-8") as prompts,
        (HERE / "outputs.tsv").open(encoding="utf-8") as outputs,
    ):
        next(outputs)
        for i, (query, decision) in enumerate(zip(prompts, outputs, strict=True)):
            _, _, s, _, literal, _, proposed, _ = decision.split("\t")
            if s not in first and literal != proposed:
                first.add(s)
            elif i % 10007:
                continue
            prior = tuple(query.split("\t", 3)[3].split())
            for label in keys(prior, signs[s]):
                result[(s, label)] = Cell(Counter(), Counter(), Counter())
    return result


def winner(hist: Counter[str]) -> Choice:
    """Break ties by the complete spelling."""
    best = min(hist, key=lambda text: (-hist[text], text))
    return Choice(hist.total(), hist[best], best)


def check(totals: Counter[Key], cells: dict[Key, Cell]) -> None:
    """Check all denominators and sampled winners, including tied and empty cells."""
    masks = {s: load(HERE / (s + ".masks"), None) for s in SOURCES}
    print("applicable columns", len(totals))
    checked = 0
    for i, label, z, pair in counts("counts.tsv"):
        k = (SOURCES[i], label)
        if not totals.pop(k, 0) == z.total == pair.total:
            raise ValueError("Different source total")
        if k not in cells:
            continue
        cell = cells[k]
        if z != winner(cell.first) or pair != winner(cell.pair):
            raise ValueError("Different literal support")
        if label.startswith(("R", "1")):
            expected = winner(cell.masks) if cell.masks else None
            if masks[k[0]].get(label) != expected:
                raise ValueError("Different projection support")
        checked += 1
    if totals:
        raise ValueError("Missing source columns")
    print("sampled", len(cells), "present", checked, "absent", len(cells) - checked)


def run() -> None:
    """Use direct article row boundaries instead of intermediate paragraph stops."""
    pages = Articles("train")
    signs = {s: marks(s) for s in SOURCES}
    totals: Counter[Key] = Counter()
    cells = sample(signs)
    n = -1
    end = 0
    source = ""
    for i, e in enumerate(examples("train"), 1):
        if e.row >= end:
            while e.row >= end:
                n += 1
                end = pages.rows[n + 1]
            source = SOURCES[portion(str(pages.ids[n])) // 2]
        for label in keys(e.prior, signs[source]):
            key = (source, label)
            totals[key] += 1
            if key in cells:
                cells[key].add(e)
        if i % 10_000_000 == 0:
            print(i, "marks", flush=True)
    check(totals, cells)


if __name__ == "__main__":
    run()
