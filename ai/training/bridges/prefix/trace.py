"""Try the novel-pair procedure on an opening and inspect its source passages."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.prefix.align import Archive, Origin
from ai.training.bridges.prefix.write import Prompt, complete
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG
from ai.training.completion.index import Index
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.bridges.prefix.align import Tail


def titles(path: Path) -> list[str]:
    """Read only the source identifiers in training order."""
    with path.open(encoding="utf-8") as f:
        return [row.split()[1] for row in f if row.startswith("train\t")]


def spelling(t: Index, words: Sequence[int]) -> str:
    """Distinguish arbitrary new spellings from paragraph ends."""
    return " ".join(
        (t.words[x] if x else "<end>") if x >= 0 else "<unseen>" for x in words
    )


def witness(archive: Archive, query: Tail) -> str:
    """Find the earliest position for a particular ordered Collection."""
    t = archive.table
    if not query or query[0] <= 0:
        return ""
    width = min(len(query) - int(query[-1] == 0), 3)
    found = t.witnesses(query[:width], width)
    for end in sorted(found):
        first = end + 1 - width
        if tuple(t.text[first : first + len(query)]) != query:
            continue
        start, stop = t.starts[t.row(first) : t.row(first) + 2]
        body = t.text[max(start, first - 3) : min(stop, first + len(query) + 3)]
        book = titles(PG / "books.tsv")[archive.book(first)]
        return (
            f"{book} paragraph {t.row(first)} at {first - start}   {spelling(t, body)}"
        )
    return ""


def display(archive: Archive, p: Prompt, origin: Origin) -> None:
    """Trace the support of the opening and each completed ending."""
    t = archive.table
    x = origin.x
    u = p.visible[-2]
    y = p.alternatives[0]
    first = origin.extend(p.visible[:-2], ())
    extent = p.visible[-first.length - 2 : -2]
    extra = archive.borrowed(u, y, (), extent)
    print("possible partners", spelling(t, p.alternatives))
    print("places retained", spelling(t, extent), "_", t.words[x])
    print("source after substitution", spelling(t, (*extent, u, y)))
    guesses = complete(origin, p, 6)
    for name, z in guesses.items():
        if name not in {
            "last",
            "earlier",
            "backward",
            "keep",
            "align0",
            "alignall",
            "swap0",
        }:
            continue
        print(name, spelling(t, z))
    names = {"last", "earlier", "align0", "swap0"}
    keys = sorted({z[0] for n, z in guesses.items() if n in names})
    print("first candidates by count   x alone / longer / borrowed for Align")
    for w in keys:
        print(spelling(t, [w]), first.plain[w], first.earlier[w], extra[w])
        if extra[w]:
            print("earliest borrowed support", witness(archive, (*extent, u, y, w)))
    seen = set()
    for name, z in guesses.items():
        if name not in names or z in seen:
            continue
        own = witness(archive, (x, *z))
        swapped = witness(archive, (u, y, *z))
        print(name, "after actual x ", own or "absent")
        print(name, "after donor u y", swapped or "absent")
        seen.add(z)


def run(words: str) -> None:
    """Take the visible prefix and find its quartet without any answer choices."""
    prompt = tokenize(words).casefold().split()[-10:]
    if len(prompt) < 4 or not prompt[-2].isalpha():
        raise ValueError(
            "Use at least four tokens with letters at the penultimate position"
        )
    archive = Archive.open()
    for g in read():
        if prompt[-1] not in g.words:
            continue
        p = Prompt.make(archive, g, g.words.index(prompt[-1]), prompt)
        a = Index(TATOEBA / "index")
        if archive.table.contains(p.visible[-2:]) or a.contains(a.encode(prompt[-2:])):
            raise ValueError("The last pair already occurred in A or B")
        print("opening", " ".join(prompt))
        o = Origin(archive, p.visible[-1])
        display(archive, p, o)
        o.close()
        return
    raise ValueError("The final spelling must be in the 410 selected groups")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt")
    try:
        run(parser.parse_args().prompt)
    except ValueError as e:
        parser.error(str(e))
