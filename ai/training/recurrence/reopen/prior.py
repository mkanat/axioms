"""Check which longer replies had a complete training witness, after scoring."""

from __future__ import annotations

import argparse
import mmap
from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.recurrence.ledger import SOURCE, clean, load
from ai.training.recurrence.novel import locate, scan
from ai.training.recurrence.reopen.chain import NAMES, OUT, PAIRS, pages
from ai.training.recurrence.reopen.report import HERE, returns
from ai.training.recurrence.reopen.verify import INDEX, panels, trails

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.openings import Vocab


class Case(NamedTuple):
    """A correct run of twelve or more, or any sampled twelve-token reply."""

    row: int
    cut: int
    words: Seq
    arms: Seq
    moved: Seq
    visible: bool
    panel: str
    exact: bool


def contained(text: Seq, words: Seq) -> bool:
    """Check exact contiguous reuse from the initial prompt."""
    return any(
        text[i : i + len(words)] == words for i in range(len(text) - len(words) + 1)
    )


def cases(v: Vocab, split: str) -> Iterator[Case]:
    """Use the writer's actual output, including wrong replies, on the blind sample."""
    labels = panels(split)
    issued = groupby(trails(split), key=lambda t: t.row)
    local = (OUT / f"{split}.words").read_text(encoding="utf-8").splitlines()
    extra = {i: v.ids[w] for i, w in enumerate(local, v.first_new)}
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as source:
        for page, raw in zip(pages(split), source, strict=True):
            r = page[0].row
            line = tuple(v.encode(raw))
            if r in labels:
                row, batch = next(issued)
                if r != row:
                    raise ValueError("Mismatched sample")
                for t in batch:
                    q = len(t.steps[0].visible)
                    words = tuple(extra.get(x, x) for x in t.written[:12])
                    if len(words) < 12 or 0 in words:
                        continue
                    arms = (t.arm,)
                    moved = any(
                        len(d.visible) - q + d.offset < 12 and d.offset < len(d.reply)
                        for d in t.steps
                    )
                    yield Case(
                        r,
                        q,
                        words,
                        arms,
                        arms if moved else (),
                        contained(line[:q], words),
                        labels[r],
                        words == line[q : q + 12],
                    )
            if all(max(e.matched) < 12 for e in page):
                continue
            for e, slots in zip(page, returns(page), strict=True):
                for k in (12, 24, 36):
                    if e.left < k or max(e.matched) < k:
                        break
                    arms = tuple(i for i, j in enumerate(e.matched) if j >= k)
                    moved = tuple(b for j, (_, b) in enumerate(PAIRS) if slots[j] < k)
                    q = e.cut
                    words = line[q : q + k]
                    yield Case(
                        r,
                        q,
                        words,
                        arms,
                        moved,
                        contained(line[:q], words),
                        "exact",
                        exact=True,
                    )


def pieces(words: Seq) -> Iterator[Seq]:
    """Separate the six-token blocks at the original decision boundaries."""
    for i in range(0, len(words), 6):
        yield words[i : i + 6]


def other_paragraphs(v: Vocab, missing: set[Seq]) -> set[Seq]:
    """Avoid accumulating read-only mapped pages while checking the larger corpus."""
    seen: set[Seq] = set()
    for part in shards():
        table = Index(part.directory)
        for i, seq in enumerate(sorted(missing - seen)):
            if locate(table, v, seq, part.first)[0] >= 0:
                seen.add(seq)
            if i % 512 == 511:
                for view in (table.text, table.positions):
                    file = view.obj
                    if isinstance(file, mmap.mmap):
                        file.madvise(mmap.MADV_DONTNEED)
        print(part.name, len(seen), flush=True)
        del table
    return seen


def run(split: str) -> None:
    """Count novel hits separately from novelty among sampled predictions."""
    v = load(split)
    examples = list(cases(v, split))
    keys = {c.words for c in examples}
    keys.update(p for c in examples for p in pieces(c.words))
    leads = set(scan(v, keys, INDEX, 0))
    all_rows = leads | other_paragraphs(v, keys - leads)
    totals: dict[tuple[str, str, int], Counter[str]] = defaultdict(Counter)
    distinct: dict[tuple[str, str, int], set[int]] = defaultdict(set)
    clear = clean(split)
    with (OUT / f"{split}.new_replies").open("w", encoding="ascii") as records:
        for e in examples:
            groups = [e.panel]
            if e.panel == "exact" and e.row in clear:
                groups.append("clear")
            novel = e.words not in all_rows and not e.visible
            if novel:
                print(
                    e.panel,
                    e.row,
                    e.cut,
                    len(e.words),
                    int(e.exact),
                    *e.arms,
                    file=records,
                )
            for i in e.arms:
                for p in groups:
                    key = p, NAMES[i], len(e.words)
                    c = totals[key]
                    c["replies"] += 1
                    c["correct"] += e.exact
                    c["lead"] += e.words in leads
                    c["paragraph"] += e.words in all_rows
                    if novel:
                        c["new"] += 1
                        c["new_correct"] += e.exact
                        c["new_with_X"] += i in e.moved
                        c["new_seen_blocks"] += all(
                            piece in all_rows for piece in pieces(e.words)
                        )
                        distinct[key].add(e.row)
    with (HERE / f"{split}.prior.tsv").open("w", encoding="ascii") as out:
        fields = [
            "replies",
            "correct",
            "lead",
            "paragraph",
            "new",
            "new_correct",
            "new_with_X",
            "new_seen_blocks",
        ]
        print("panel", "writer", "k", *fields, "new_pages", sep="\t", file=out)
        for panel in ("exact", "clear", "broad", "gate"):
            for length in (12, 24, 36) if panel in {"exact", "clear"} else (12,):
                for name in NAMES:
                    key = panel, name, length
                    c = totals[key]
                    print(
                        *key,
                        *(c[f] for f in fields),
                        len(distinct[key]),
                        sep="\t",
                        file=out,
                    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
