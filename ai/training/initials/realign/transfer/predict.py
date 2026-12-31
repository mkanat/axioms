"""Seal extensions from visible prefixes only. Check source membership independently."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.discover import WORK as ORIGINAL
from ai.training.initials.inventory import following
from ai.training.initials.realign.learn import HALVES
from ai.training.initials.realign.paths import portion
from ai.training.initials.realign.transfer.build import DEST, METHODS, Entry, read

if TYPE_CHECKING:
    from collections.abc import Iterator


COLUMNS = DEST / "columns"
BASE = ("row", "column", "source", "z", "pair", "vote_z", "vote_pair", "seen")
HEADER = (*BASE, "page_id", "short", "count", "pages", "names", *METHODS)


def visible() -> Iterator[tuple[str, str, str, str]]:
    """Read all original windows, keeping every visible S without inspecting the future."""
    with (ORIGINAL / "train.windows").open("rb") as f:
        for line in f:
            row, col, prior, later = line.split(b"\t")
            word = prior.rsplit(b" ", 1)[-1]
            if 2 <= len(word) <= 7 and word.isalpha() and word.isupper():
                yield row.decode(), col.decode(), prior.decode(), later.decode()


def prepare() -> None:
    """Separate columns for the writer and scorer, verifying the literal input exactly."""
    pages = Articles("train")
    counts: Counter[tuple[str, str]] = Counter()
    groups: Counter[str] = Counter()
    with (
        (COLUMNS / "prompts.tsv").open(encoding="utf-8") as external,
        (DEST / "visible.tsv").open("w", encoding="utf-8") as contexts,
        (DEST / "right.tsv").open("w", encoding="utf-8") as truth,
    ):
        for line, (r, c, prior, later) in zip(external, visible(), strict=True):
            page = pages.by_row(int(r)).page
            part = portion(page) // 2
            source = HALVES[1 - part]
            s = prior.rsplit(" ", 1)[-1]
            counts[(HALVES[part], s)] += 1
            groups[source] += 1
            if line != f"{r}\t{c}\t{source}\t{prior}" + "\n":
                raise ValueError("Source mismatch")
            contexts.write(f"{r}\t{c}\t{source}\t{page}\t{s}" + "\n")
            tokens = tuple(later.split())
            truth.write(
                "\t".join((r, c, following(tokens, 1), following(tokens, 2))) + "\n"
            )
    with (DEST / "seen.tsv").open("w", encoding="utf-8") as f:
        for (group, s), n in sorted(counts.items()):
            f.write(f"{group}\t{s}\t{n}\n")
    print("openings by source", sorted(groups.items()), "total", groups.total())


def proposals() -> None:
    """Save the planned names and both earlier continuations on every visible trial."""
    book = read()
    with (DEST / "seen.tsv").open(encoding="utf-8") as f:
        seen = {(g, s): n for g, s, n in (line.split() for line in f)}
    missing = Entry(0, 0, 0, {})
    with (
        (DEST / "visible.tsv").open(encoding="utf-8") as contexts,
        (COLUMNS / "outputs.tsv").open(encoding="utf-8") as original,
        (DEST / "outputs.tsv").open("w", encoding="utf-8") as saved,
    ):
        if tuple(original.readline().split()) != BASE:
            raise ValueError("Unexpected original columns")
        saved.write("\t".join(HEADER) + "\n")
        for line, raw in zip(contexts, original, strict=True):
            r, c, source, page, s = line.split()
            first = raw.removesuffix("\n").split("\t")
            if (
                first[:3] != [r, c, source]
                or len(first) != len(BASE)
                or first[-1] != seen.get((source, s), "0")
            ):
                raise ValueError(f"Incorrect literal evidence at {r} {c}")
            e = book.get((source, s), missing)
            tags = [page, s, str(e.count), str(e.pages), str(e.competitors)]
            saved.write(
                "\t".join((*first, *tags, *(e.names.get(m, "") for m in METHODS)))
                + "\n"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "write"))
    (prepare if parser.parse_args().stage == "prepare" else proposals)()
