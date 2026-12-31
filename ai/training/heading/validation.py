"""Ask which repeated whole lines in another Wikipedia snapshot have heading marks."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus import encyclopedia, wiki
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator

WORK = ROOT / "heading"


class Frequency(NamedTuple):
    """Count documents and positions separately, on both sides of the line."""

    positions: int
    after_long: int
    before_long: int
    documents: int
    after_docs: int
    before_docs: int


def counts() -> dict[str, Frequency]:
    """Load exact case-sensitive paragraph spellings found in at least 32 pages."""
    result = {}
    with (WORK / "mass.tsv").open(encoding="utf-8") as f:
        for row in f:
            word, *numbers = row.rstrip("\n").split("\t")
            result[word] = Frequency(*map(int, numbers))
    return result


def clean(row: str) -> str:
    """Rejoin WikiText hyphens before reapplying the original tokenizer."""
    return encyclopedia.tokenize(row.replace(" @-@ ", "-"))


def marked(row: str) -> tuple[int, str]:
    """Remove only paired marks, retaining their depth for evaluation."""
    fields = row.split()
    n = 0
    while 2 * n < len(fields) - 1 and fields[n] == fields[-n - 1] == "=":
        n += 1
    return n, clean(" ".join(fields[n : len(fields) - n]))


def other() -> Iterator[tuple[str, Counter[tuple[bool, str]]]]:
    """Visit each normalized WikiText title just once in source order."""
    seen: set[str] = set()
    for split in wiki.FILES:
        title = ""
        sheet: Counter[tuple[bool, str]] = Counter()
        for heading, text in wiki.lines(split):
            if heading:
                depth, word = marked(text)
                if depth == 1:
                    if title:
                        yield title, sheet
                    title = word.casefold()
                    if title in seen:
                        title = ""
                    else:
                        seen.add(title)
                    sheet = Counter()
                    continue
            else:
                word = clean(text)
            if title:
                sheet[(heading, word)] += 1
        if title:
            yield title, sheet


def summarize() -> None:
    """Check all short rows against exact training spellings at several thresholds."""
    table = counts()
    choices = [s for s, r in table.items() if 2 * r.before_docs >= r.documents]
    print("repeated", len(table), "before long", len(choices))
    print("widths", Counter(len(x.split()) for x in choices).most_common(12))
    print("leaders", sorted(choices, key=lambda x: -table[x].documents)[:12])
    articles = dict(other())
    with (encyclopedia.DEST / "train.titles").open(encoding="utf-8") as f:
        known = set(articles).intersection(line.rstrip("\n").casefold() for line in f)
    with (
        (encyclopedia.DEST / "dev.titles").open(encoding="utf-8") as dev,
        (encyclopedia.DEST / "test.titles").open(encoding="utf-8") as test,
    ):
        held = (
            set(articles).intersection(
                line.rstrip("\n").casefold()
                for stream in (dev, test)
                for line in stream
            )
            - known
        )
    print("WikiText", len(articles), "matched title", len(known), "held", len(held))
    panels: dict[str, Counter[tuple[bool, str]]] = defaultdict(Counter)
    for title, sheet in articles.items():
        panels["all"].update(sheet)
        if title not in known:
            panels["outside"].update(sheet)
        if title in held:
            panels["held"].update(sheet)
    for label, panel in panels.items():
        for truth in (True, False):
            data: Counter[str] = Counter()
            for (heading, word), amount in panel.items():
                if truth != heading:
                    continue
                data["rows"] += amount
                short = 0 < len(word.split()) <= 6
                data["short"] += short * amount
                r = table.get(word)
                if not r:
                    continue
                data["seen"] += amount
                data["seen-short"] += short * amount
                data["after"] += (2 * r.after_docs >= r.documents) * amount
                if 2 * r.before_docs >= r.documents:
                    data["before"] += amount
                    data["before-short"] += short * amount
                data["writer"] += (short and r.before_docs >= 32) * amount
            print(label, truth, dict(data))


if __name__ == "__main__":
    summarize()
