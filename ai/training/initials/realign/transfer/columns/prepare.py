"""Reconstruct the original letter assignments and marks in two disjoint sources."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.collect import positions, sign
from ai.training.initials.controls import marked
from ai.training.initials.realign.inverse import prefix
from ai.training.initials.realign.paths import TRAIN, WORK, Uses, portion
from ai.training.initials.realign.writing import winners

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows

HERE = WORK / "transfer" / "columns"
SOURCES = ("01", "23")


class Item(NamedTuple):
    """Use one nearest assignment per row, irrespective of ambiguity."""

    source: str
    prior: Words
    mask: str


def items(pages: Articles | None = None) -> Iterator[Item]:
    """Verify the assignment, location and page split on the first pass."""
    with TRAIN.open(encoding="utf-8") as rows:
        for line in rows:
            group, page, row, _, p, short, options = line.split("\t")
            t = Item(SOURCES[int(group) // 2], tuple(p.split()), options.split()[0])
            if pages is not None:
                i = bisect_right(pages.rows, int(row)) - 1
                if str(pages.ids[i]) != page or portion(page) != int(group):
                    raise ValueError("Changed assignment of a page to a source")
                if positions(t.prior, short) != t.mask:
                    raise ValueError("Changed original reading")
            yield t


def prepare() -> None:
    """Assign paragraphs and learn omission signs, with no pooled evidence."""
    HERE.mkdir(parents=True, exist_ok=True)
    pages = Articles("train")
    labels = {s: Uses() for s in SOURCES}
    for t in items(pages):
        labels[t.source].add(t.prior, t.mask)
    for s, counts in labels.items():
        names = counts.markers()
        (HERE / (s + ".marks")).write_text(
            "".join(w + "\n" for w in sorted(names)), encoding="utf-8"
        )
        print(s, "omissions", len(names), "visible", sum(sign(w) != "." for w in names))
    n: Counter[str] = Counter()
    with (HERE / "ends").open("w", encoding="ascii") as out:
        for i, page in enumerate(pages.ids):
            side = portion(str(page)) // 2
            n[SOURCES[side]] += 1
            out.write(f"{pages.rows[i + 1]}\t{1 << side}\n")
    print("pages", *sorted(n.items()))


def marks(source: str) -> set[str]:
    """Read only the marks of the designated source."""
    return set((HERE / (source + ".marks")).read_text(encoding="utf-8").splitlines())


def count_masks() -> None:
    """Count the exact bit strings in the two columns needed for Prefer."""
    names = {k: marks(k) for k in SOURCES}
    cells: dict[str, Rows] = {k: Counter() for k in SOURCES}
    for source, prior, mask in items():
        cells[source][("R" + marked(prior, names[source]), mask)] += 1
        if prefix(prior[-1]):
            cells[source][("1" + prior[-1], mask)] += 1
    for source, values in cells.items():
        table = winners(values)
        with (HERE / (source + ".masks")).open("w", encoding="utf-8") as f:
            for label, (total, support, answer) in sorted(table.items()):
                f.write(f"{label}\t{total}\t{support}\t{answer}\n")
        print(
            source,
            "aligned",
            sum(v.total for k, v in table.items() if k.startswith("R")),
            "after capitals",
            sum(v.total for k, v in table.items() if k.startswith("1")),
        )


if __name__ == "__main__":
    prepare()
    count_masks()
